"""Cost tracking and targets for HomeFirst AI.

Addresses P8 gap: "No cost target has been set, no actual cost-per-call has been measured."

This module provides:
1. Cost targets and thresholds
2. Per-call cost tracking
3. Alerting for high-cost calls
4. Cost metrics for monitoring
"""

import logging
import os
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

log = logging.getLogger("mortgage.cost_tracking")


# Cost targets based on Gemini Live API pricing
@dataclass
class CostTargets:
    """Cost targets and thresholds for monitoring."""

    # Per-call targets
    max_cost_per_call: float = 0.25  # Maximum acceptable cost per call
    target_cost_per_call: float = 0.08  # Target average cost per call
    alert_threshold: float = 0.50  # Alert if call exceeds this

    # Token budget per call
    max_audio_input_tokens: int = 50_000  # ~5 minutes of audio input
    max_audio_output_tokens: int = 30_000  # ~3 minutes of audio output

    # Session limits
    max_call_duration_seconds: int = 600  # 10 minutes max

    @classmethod
    def from_env(cls) -> "CostTargets":
        """Load cost targets from environment variables."""
        return cls(
            max_cost_per_call=float(os.getenv("COST_MAX_PER_CALL", "0.25")),
            target_cost_per_call=float(os.getenv("COST_TARGET_PER_CALL", "0.08")),
            alert_threshold=float(os.getenv("COST_ALERT_THRESHOLD", "0.50")),
            max_audio_input_tokens=int(os.getenv("COST_MAX_AUDIO_INPUT", "50000")),
            max_audio_output_tokens=int(os.getenv("COST_MAX_AUDIO_OUTPUT", "30000")),
            max_call_duration_seconds=int(os.getenv("COST_MAX_DURATION", "600")),
        )


# Gemini Live API pricing (as of 2024)
PRICING = {
    "audio_input_per_1m": float(os.getenv("TOKEN_PRICE_IN_AUDIO", "0.70")),  # $0.70 per 1M tokens
    "audio_output_per_1m": float(os.getenv("TOKEN_PRICE_OUT_AUDIO", "2.10")),  # $2.10 per 1M tokens
    "text_input_per_1m": float(os.getenv("TOKEN_PRICE_IN_TEXT", "0.075")),  # $0.075 per 1M tokens
    "text_output_per_1m": float(os.getenv("TOKEN_PRICE_OUT_TEXT", "0.30")),  # $0.30 per 1M tokens
}


@dataclass
class CallCost:
    """Cost tracking for a single call."""

    session_id: str
    start_time: datetime = field(default_factory=datetime.now)
    end_time: datetime | None = None

    # Token counts by modality
    audio_input_tokens: int = 0
    audio_output_tokens: int = 0
    text_input_tokens: int = 0
    text_output_tokens: int = 0

    # Computed cost
    _cost_usd: float | None = None

    def add_usage(self, usage_data: dict[str, int]) -> None:
        """Add token usage from a turn."""
        self.audio_input_tokens += usage_data.get("audio_input", 0)
        self.audio_output_tokens += usage_data.get("audio_output", 0)
        self.text_input_tokens += usage_data.get("text_input", 0)
        self.text_output_tokens += usage_data.get("text_output", 0)
        self._cost_usd = None  # Invalidate cached cost

    @property
    def cost_usd(self) -> float:
        """Calculate total cost in USD."""
        if self._cost_usd is not None:
            return self._cost_usd

        cost = 0.0
        cost += (self.audio_input_tokens / 1_000_000) * PRICING["audio_input_per_1m"]
        cost += (self.audio_output_tokens / 1_000_000) * PRICING["audio_output_per_1m"]
        cost += (self.text_input_tokens / 1_000_000) * PRICING["text_input_per_1m"]
        cost += (self.text_output_tokens / 1_000_000) * PRICING["text_output_per_1m"]

        self._cost_usd = round(cost, 6)
        return self._cost_usd

    @property
    def duration_seconds(self) -> float | None:
        """Get call duration in seconds."""
        if self.end_time is None:
            return (datetime.now() - self.start_time).total_seconds()
        return (self.end_time - self.start_time).total_seconds()

    @property
    def total_tokens(self) -> int:
        """Get total token count."""
        return (
            self.audio_input_tokens
            + self.audio_output_tokens
            + self.text_input_tokens
            + self.text_output_tokens
        )

    def finalize(self) -> None:
        """Mark call as complete."""
        self.end_time = datetime.now()

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for API response."""
        return {
            "session_id": self.session_id,
            "cost_usd": self.cost_usd,
            "duration_seconds": self.duration_seconds,
            "tokens": {
                "audio_input": self.audio_input_tokens,
                "audio_output": self.audio_output_tokens,
                "text_input": self.text_input_tokens,
                "text_output": self.text_output_tokens,
                "total": self.total_tokens,
            },
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None,
        }


class CostTracker:
    """Track costs across multiple calls."""

    def __init__(self, targets: CostTargets | None = None):
        self.targets = targets or CostTargets.from_env()
        self.calls: dict[str, CallCost] = {}
        self.completed_calls: list[CallCost] = []

    def start_call(self, session_id: str) -> CallCost:
        """Start tracking a new call."""
        cost = CallCost(session_id=session_id)
        self.calls[session_id] = cost
        return cost

    def get_call(self, session_id: str) -> CallCost | None:
        """Get cost tracking for a call."""
        return self.calls.get(session_id)

    def add_usage(self, session_id: str, usage_data: dict[str, int]) -> None:
        """Add token usage for a call."""
        cost = self.calls.get(session_id)
        if cost:
            cost.add_usage(usage_data)
            self._check_alerts(cost)

    def end_call(self, session_id: str) -> CallCost | None:
        """End tracking for a call."""
        cost = self.calls.pop(session_id, None)
        if cost:
            cost.finalize()
            self.completed_calls.append(cost)
            self._log_call_cost(cost)
        return cost

    def _check_alerts(self, cost: CallCost) -> None:
        """Check if call exceeds cost thresholds."""
        if cost.cost_usd > self.targets.alert_threshold:
            log.warning(
                "HIGH_COST_ALERT session=%s cost=$%.3f threshold=$%.2f",
                cost.session_id,
                cost.cost_usd,
                self.targets.alert_threshold,
            )

        if cost.audio_input_tokens > self.targets.max_audio_input_tokens:
            log.warning(
                "TOKEN_LIMIT_ALERT session=%s audio_input=%d limit=%d",
                cost.session_id,
                cost.audio_input_tokens,
                self.targets.max_audio_input_tokens,
            )

    def _log_call_cost(self, cost: CallCost) -> None:
        """Log final call cost."""
        status = "OK" if cost.cost_usd <= self.targets.max_cost_per_call else "HIGH"
        log.info(
            "CALL_COST session=%s cost=$%.4f duration=%.1fs tokens=%d status=%s",
            cost.session_id,
            cost.cost_usd,
            cost.duration_seconds or 0,
            cost.total_tokens,
            status,
        )

    def get_summary(self) -> dict[str, Any]:
        """Get cost tracking summary."""
        completed = self.completed_calls[-100:]  # Last 100 calls

        if not completed:
            return {
                "total_calls": 0,
                "total_cost_usd": 0,
                "avg_cost_per_call": 0,
                "targets": {
                    "max_per_call": self.targets.max_cost_per_call,
                    "target_per_call": self.targets.target_cost_per_call,
                    "alert_threshold": self.targets.alert_threshold,
                },
            }

        total_cost = sum(c.cost_usd for c in completed)
        avg_cost = total_cost / len(completed)
        avg_duration = sum(c.duration_seconds or 0 for c in completed) / len(completed)

        return {
            "total_calls": len(completed),
            "total_cost_usd": round(total_cost, 4),
            "avg_cost_per_call": round(avg_cost, 4),
            "avg_duration_seconds": round(avg_duration, 1),
            "calls_over_target": sum(
                1 for c in completed if c.cost_usd > self.targets.target_cost_per_call
            ),
            "calls_over_max": sum(
                1 for c in completed if c.cost_usd > self.targets.max_cost_per_call
            ),
            "targets": {
                "max_per_call": self.targets.max_cost_per_call,
                "target_per_call": self.targets.target_cost_per_call,
                "alert_threshold": self.targets.alert_threshold,
            },
            "active_calls": len(self.calls),
        }

    def get_last_call(self) -> dict[str, Any] | None:
        """Get details of the last completed call."""
        if not self.completed_calls:
            return None
        return self.completed_calls[-1].to_dict()


# Global tracker instance
_tracker: CostTracker | None = None


def get_tracker() -> CostTracker:
    """Get the global cost tracker."""
    global _tracker
    if _tracker is None:
        _tracker = CostTracker()
    return _tracker
