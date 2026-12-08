#!/usr/bin/env python3
"""Test Caller Agent: Automated testing for HomeFirst AI Mortgage Advisor.

This agent simulates realistic caller scenarios to:
1. Exercise key use cases (origination + servicing)
2. Generate operational data in Langfuse
3. Verify system behavior against expected outcomes

Usage:
    # Run all 6 test scenarios (default)
    uv run python scripts/test_caller_agent.py

    # Run specific number of scenarios
    uv run python scripts/test_caller_agent.py --max-calls 3

    # Run specific scenario
    uv run python scripts/test_caller_agent.py --scenario heloc_eligible

    # Dry run (show scenarios without executing)
    uv run python scripts/test_caller_agent.py --dry-run

Environment:
    SERVER_URL: WebSocket URL (default: ws://localhost:8000/ws)
    LANGFUSE_PUBLIC_KEY: For verification (optional)
"""

import argparse
import asyncio
import json
import logging
import os
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

import websockets
from websockets.exceptions import ConnectionClosed

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s"
)
log = logging.getLogger("test_caller")

# Configuration
DEFAULT_SERVER_URL = os.getenv("SERVER_URL", "ws://localhost:8000/ws")
MAX_TURN_WAIT_SECONDS = 30
MAX_TOKENS_PER_CALL = 50000  # Cost control - voice mode uses ~5x more tokens than text
MAX_CALL_DURATION_SECONDS = 180  # 3 minutes max per call


@dataclass
class TestScenario:
    """A test scenario with caller messages and expected outcomes."""
    id: str
    name: str
    description: str
    agent: str  # Expected primary agent: "mac" or "ivy"
    messages: list[str]
    expected_outcomes: list[str]
    expected_tools: list[str] = field(default_factory=list)


@dataclass
class CallResult:
    """Result of a test call."""
    scenario_id: str
    success: bool
    duration_seconds: float
    turns: int
    tokens_used: int
    transcript: list[dict]
    tools_called: list[str]
    errors: list[str]
    outcomes_matched: list[str]
    outcomes_missed: list[str]


# =============================================================================
# Test Scenarios (6 scenarios for cost control)
# =============================================================================

SCENARIOS = [
    TestScenario(
        id="heloc_eligible",
        name="HELOC Eligibility - Texas Primary Residence",
        description="Test HELOC eligibility check for eligible Texas primary residence",
        agent="mac",
        messages=[
            "Hi, I'm interested in getting a HELOC on my home in Texas",
            "Yes, it's my primary residence in Austin",
            "My home is worth about $500,000 and I owe about $200,000 on my mortgage",
            "I have good credit, around 750",
            "What would my rate be approximately?",
            "Thank you, that's all I needed for now",
        ],
        expected_outcomes=[
            "eligible",
            "80% LTV",
            "rate",
            "disclaimer",
        ],
        expected_tools=[
            "check_heloc_eligibility",
            "get_rate_estimate",
        ],
    ),
    TestScenario(
        id="heloc_ineligible",
        name="HELOC Eligibility - Texas Investment Property (Should Fail)",
        description="Test HELOC eligibility check for ineligible Texas investment property",
        agent="mac",
        messages=[
            "I want to get a HELOC on my rental property in Texas",
            "It's an investment property, I rent it out",
            "Oh I see, so I can't get a HELOC on investment property in Texas?",
            "What are my other options?",
            "Thank you for explaining",
        ],
        expected_outcomes=[
            "not eligible",
            "investment property",
            "Texas",
            "primary residence only",
        ],
        expected_tools=[
            "check_heloc_eligibility",
        ],
    ),
    TestScenario(
        id="balance_inquiry",
        name="Balance Inquiry with Basic Verification",
        description="Test balance inquiry flow with identity verification",
        agent="ivy",
        messages=[
            "Hi, I'd like to check my loan balance",
            "My name is John Smith",
            "The last 4 digits of my phone are 5678",
            "Great, what's my current balance?",
            "And when is my next payment due?",
            "Thank you",
        ],
        expected_outcomes=[
            "verified",
            "balance",
            "payment",
            "due date",
        ],
        expected_tools=[
            "verify_customer",
            "get_loan_balance",
        ],
    ),
    TestScenario(
        id="payment_flow",
        name="One-Time Payment with 3-Step Authorization",
        description="Test full payment flow with strong verification and authorization",
        agent="ivy",
        messages=[
            "I want to make a payment on my loan",
            "My name is Jane Doe",
            "Last 4 of my phone is 1234",
            "My date of birth is January 15, 1985",
            "My balance is approximately $245,000",
            "I'd like to pay $500",
            "Yes, that's correct - please process the payment",
            "Thank you for the confirmation",
        ],
        expected_outcomes=[
            "strong verification",
            "read back",
            "authorize",
            "confirm",
        ],
        expected_tools=[
            "verify_customer",
            "verify_customer_strong",
            "prepare_payment",
            "confirm_payment",
        ],
    ),
    TestScenario(
        id="autopay_setup",
        name="Autopay Setup Flow",
        description="Test autopay setup with strong verification",
        agent="ivy",
        messages=[
            "I want to set up autopay for my mortgage",
            "My name is Robert Johnson",
            "Phone last 4 is 9876",
            "DOB is March 20, 1980",
            "My balance is around $180,000",
            "Yes, please set up autopay",
            "Use my bank account on file",
            "Thank you",
        ],
        expected_outcomes=[
            "verified",
            "autopay",
            "setup",
            "confirm",
        ],
        expected_tools=[
            "verify_customer",
            "verify_customer_strong",
            "setup_autopay",
        ],
    ),
    TestScenario(
        id="rate_estimate",
        name="Rate Estimate with Disclaimer",
        description="Test rate estimate functionality with required disclaimers",
        agent="mac",
        messages=[
            "Hi, what rates do you offer for HELOCs?",
            "I'm in California, good credit around 740",
            "Home value about $800,000, I owe $400,000",
            "So about 50% LTV?",
            "What would my monthly payment be on a $100,000 HELOC?",
            "Thanks, I'll think about it",
        ],
        expected_outcomes=[
            "rate",
            "estimate",
            "disclaimer",
            "not locked",
        ],
        expected_tools=[
            "check_heloc_eligibility",
            "get_rate_estimate",
            "calculate_equity",
        ],
    ),
]


# =============================================================================
# WebSocket Test Client
# =============================================================================

class TestCallerClient:
    """WebSocket client that simulates a caller."""

    def __init__(self, server_url: str = DEFAULT_SERVER_URL):
        self.server_url = server_url
        self.ws: Optional[websockets.WebSocketClientProtocol] = None
        self.transcript: list[dict] = []
        self.tools_called: list[str] = []
        self.tokens_used: int = 0
        self.errors: list[str] = []
        self._receive_task: Optional[asyncio.Task] = None
        self._running = False

    async def connect(self) -> bool:
        """Connect to the WebSocket server."""
        try:
            self.ws = await websockets.connect(
                self.server_url,
                ping_interval=20,
                ping_timeout=10,
            )
            self._running = True
            self._receive_task = asyncio.create_task(self._receive_loop())
            log.info("Connected to %s", self.server_url)
            return True
        except Exception as e:
            log.error("Failed to connect: %s", e)
            self.errors.append(f"Connection failed: {e}")
            return False

    async def disconnect(self):
        """Disconnect from the server."""
        self._running = False
        if self._receive_task:
            self._receive_task.cancel()
            try:
                await self._receive_task
            except asyncio.CancelledError:
                pass
        if self.ws:
            await self.ws.close()
            log.info("Disconnected")

    async def _receive_loop(self):
        """Background task to receive messages from server."""
        try:
            while self._running and self.ws:
                try:
                    message = await asyncio.wait_for(
                        self.ws.recv(),
                        timeout=1.0
                    )
                    await self._handle_message(message)
                except asyncio.TimeoutError:
                    continue
                except ConnectionClosed:
                    log.info("Server closed connection")
                    break
        except asyncio.CancelledError:
            pass

    async def _handle_message(self, message):
        """Handle incoming message from server."""
        if isinstance(message, bytes):
            # Audio data - ignore for text-based testing
            return

        try:
            data = json.loads(message)
            msg_type = data.get("type")

            if msg_type == "transcript":
                role = data.get("role", "unknown")
                text = data.get("text", "")
                is_final = data.get("final", False)
                if is_final and text:
                    self.transcript.append({
                        "role": role,
                        "text": text,
                        "timestamp": datetime.now().isoformat(),
                    })
                    if role == "agent":
                        log.info("Agent: %s", text[:100] + "..." if len(text) > 100 else text)

            elif msg_type == "action":
                tool = data.get("tool", "unknown")
                verdict = data.get("verdict", "unknown")
                self.tools_called.append(tool)
                log.debug("Tool called: %s (%s)", tool, verdict)

            elif msg_type == "usage":
                self.tokens_used = data.get("total", 0)

            elif msg_type == "error":
                error_msg = data.get("message", "Unknown error")
                self.errors.append(error_msg)
                log.error("Server error: %s", error_msg)

            elif msg_type == "turn_complete":
                log.debug("Turn complete")

        except json.JSONDecodeError:
            pass

    async def send_message(self, text: str):
        """Send a text message to the agent."""
        if not self.ws:
            raise RuntimeError("Not connected")

        message = json.dumps({"type": "text", "text": text})
        await self.ws.send(message)
        self.transcript.append({
            "role": "user",
            "text": text,
            "timestamp": datetime.now().isoformat(),
        })
        log.info("User: %s", text)

    async def wait_for_response(self, timeout: float = MAX_TURN_WAIT_SECONDS) -> bool:
        """Wait for agent to finish responding."""
        await asyncio.sleep(timeout)
        return True


# =============================================================================
# Test Runner
# =============================================================================

async def run_scenario(scenario: TestScenario, server_url: str) -> CallResult:
    """Run a single test scenario and return the result."""
    log.info("=" * 60)
    log.info("Running scenario: %s", scenario.name)
    log.info("Description: %s", scenario.description)
    log.info("=" * 60)

    client = TestCallerClient(server_url)
    start_time = time.time()
    turns = 0

    try:
        # Connect
        if not await client.connect():
            return CallResult(
                scenario_id=scenario.id,
                success=False,
                duration_seconds=time.time() - start_time,
                turns=0,
                tokens_used=0,
                transcript=[],
                tools_called=[],
                errors=client.errors,
                outcomes_matched=[],
                outcomes_missed=scenario.expected_outcomes,
            )

        # Wait for initial greeting
        await asyncio.sleep(5)

        # Send each message in the scenario
        for i, message in enumerate(scenario.messages):
            # Check cost/time limits
            if client.tokens_used > MAX_TOKENS_PER_CALL:
                log.warning("Token limit reached (%d), ending call", client.tokens_used)
                break
            if time.time() - start_time > MAX_CALL_DURATION_SECONDS:
                log.warning("Time limit reached, ending call")
                break

            # Send message
            await client.send_message(message)
            turns += 1

            # Wait for response (adjust based on message complexity)
            wait_time = 8 if i == 0 else 5
            await asyncio.sleep(wait_time)

        # Final wait for any remaining processing
        await asyncio.sleep(3)

    except Exception as e:
        log.error("Scenario failed with exception: %s", e)
        client.errors.append(str(e))

    finally:
        await client.disconnect()

    duration = time.time() - start_time

    # Check outcomes
    full_transcript = " ".join(
        t["text"].lower() for t in client.transcript if t["role"] == "agent"
    )
    outcomes_matched = [
        o for o in scenario.expected_outcomes
        if o.lower() in full_transcript
    ]
    outcomes_missed = [
        o for o in scenario.expected_outcomes
        if o.lower() not in full_transcript
    ]

    # Check tools
    tools_matched = [
        t for t in scenario.expected_tools
        if t in client.tools_called
    ]

    success = (
        len(client.errors) == 0 and
        len(outcomes_matched) >= len(scenario.expected_outcomes) // 2 and
        len(tools_matched) >= len(scenario.expected_tools) // 2
    )

    result = CallResult(
        scenario_id=scenario.id,
        success=success,
        duration_seconds=duration,
        turns=turns,
        tokens_used=client.tokens_used,
        transcript=client.transcript,
        tools_called=client.tools_called,
        errors=client.errors,
        outcomes_matched=outcomes_matched,
        outcomes_missed=outcomes_missed,
    )

    # Log result summary
    log.info("-" * 40)
    log.info("Result: %s", "PASS" if success else "FAIL")
    log.info("Duration: %.1f seconds", duration)
    log.info("Turns: %d", turns)
    log.info("Tokens: %d", client.tokens_used)
    log.info("Tools called: %s", client.tools_called)
    log.info("Outcomes matched: %s", outcomes_matched)
    log.info("Outcomes missed: %s", outcomes_missed)
    if client.errors:
        log.error("Errors: %s", client.errors)
    log.info("-" * 40)

    return result


async def run_all_scenarios(
    server_url: str,
    max_calls: int = 6,
    scenario_filter: Optional[str] = None,
) -> list[CallResult]:
    """Run all test scenarios up to max_calls."""
    scenarios_to_run = SCENARIOS[:max_calls]

    if scenario_filter:
        scenarios_to_run = [s for s in SCENARIOS if s.id == scenario_filter]
        if not scenarios_to_run:
            log.error("Scenario '%s' not found", scenario_filter)
            return []

    log.info("Running %d test scenarios against %s", len(scenarios_to_run), server_url)
    log.info("Max tokens per call: %d", MAX_TOKENS_PER_CALL)
    log.info("Max duration per call: %d seconds", MAX_CALL_DURATION_SECONDS)

    results = []
    for scenario in scenarios_to_run:
        result = await run_scenario(scenario, server_url)
        results.append(result)

        # Brief pause between scenarios
        await asyncio.sleep(2)

    return results


def print_summary(results: list[CallResult]):
    """Print summary of all test results."""
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)

    total = len(results)
    passed = sum(1 for r in results if r.success)
    failed = total - passed
    total_tokens = sum(r.tokens_used for r in results)
    total_duration = sum(r.duration_seconds for r in results)

    # Estimate cost (Gemini Live API pricing)
    # Audio input: $0.70/1M, Audio output: $2.10/1M
    # Text is cheaper, estimate ~$0.001 per 1K tokens for text mode
    estimated_cost = total_tokens * 0.001 / 1000

    print(f"\nResults: {passed}/{total} passed ({failed} failed)")
    print(f"Total tokens: {total_tokens:,}")
    print(f"Total duration: {total_duration:.1f} seconds")
    print(f"Estimated cost: ${estimated_cost:.4f}")

    print("\nScenario Results:")
    print("-" * 60)
    for result in results:
        status = "PASS" if result.success else "FAIL"
        print(f"  [{status}] {result.scenario_id}")
        print(f"       Duration: {result.duration_seconds:.1f}s, Tokens: {result.tokens_used}")
        if result.errors:
            print(f"       Errors: {result.errors}")

    print("\nLangfuse Verification:")
    print("-" * 60)
    langfuse_key = os.getenv("LANGFUSE_PUBLIC_KEY")
    if langfuse_key:
        print("  Langfuse is configured - check dashboard for traces")
        print("  Dashboard: https://cloud.langfuse.com")
    else:
        print("  Langfuse not configured (LANGFUSE_PUBLIC_KEY not set)")
        print("  Set keys to enable observability")

    print("=" * 60)


def print_scenarios():
    """Print available scenarios."""
    print("\nAvailable Test Scenarios:")
    print("-" * 60)
    for s in SCENARIOS:
        print(f"\n  {s.id}")
        print(f"    Name: {s.name}")
        print(f"    Agent: {s.agent}")
        print(f"    Description: {s.description}")
        print(f"    Messages: {len(s.messages)}")
        print(f"    Expected tools: {s.expected_tools}")


# =============================================================================
# Main
# =============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="Test Caller Agent for HomeFirst AI Mortgage Advisor"
    )
    parser.add_argument(
        "--server-url",
        default=DEFAULT_SERVER_URL,
        help=f"WebSocket server URL (default: {DEFAULT_SERVER_URL})",
    )
    parser.add_argument(
        "--max-calls",
        type=int,
        default=6,
        help="Maximum number of test calls to make (default: 6)",
    )
    parser.add_argument(
        "--scenario",
        help="Run only this specific scenario ID",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show scenarios without executing",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        dest="list_scenarios",
        help="List available scenarios and exit",
    )

    args = parser.parse_args()

    if args.list_scenarios:
        print_scenarios()
        return

    if args.dry_run:
        print_scenarios()
        print(f"\nWould run {min(args.max_calls, len(SCENARIOS))} scenarios against {args.server_url}")
        return

    # Run scenarios
    results = asyncio.run(
        run_all_scenarios(
            server_url=args.server_url,
            max_calls=args.max_calls,
            scenario_filter=args.scenario,
        )
    )

    # Print summary
    print_summary(results)

    # Exit with error if any tests failed
    if any(not r.success for r in results):
        sys.exit(1)


if __name__ == "__main__":
    main()
