"""Security audit logging for HomeFirst AI.

Addresses P9 gap: "security events are not logged separately from routine activity."

This module provides dedicated security event logging for:
- Verification attempts (success/failure)
- Account lockouts
- Payment authorizations
- Potential injection attempts
- Policy violations

Security events are logged to a dedicated file for easy auditing.
"""

import json
import logging
import os
from pathlib import Path
from typing import Any

# Configure security audit logger
_security_logger: logging.Logger | None = None


def _get_security_logger() -> logging.Logger:
    """Get or create the security audit logger."""
    global _security_logger

    if _security_logger is not None:
        return _security_logger

    _security_logger = logging.getLogger("security_audit")
    _security_logger.setLevel(logging.INFO)

    # Don't propagate to root logger
    _security_logger.propagate = False

    # Determine log path
    log_dir = Path(os.getenv("LOG_DIR", "logs"))
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / "security_audit.log"

    # File handler with structured format
    file_handler = logging.FileHandler(log_path)
    file_handler.setLevel(logging.INFO)

    # Structured format: timestamp | level | event_type | session_id | details
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
    )
    file_handler.setFormatter(formatter)

    _security_logger.addHandler(file_handler)

    # Also log to console in debug mode
    if os.getenv("DEBUG", "").lower() in ("true", "1", "yes"):
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        _security_logger.addHandler(console_handler)

    return _security_logger


# Event type definitions
class SecurityEventType:
    """Security event type constants."""

    # Verification events
    VERIFICATION_ATTEMPT = "VERIFICATION_ATTEMPT"
    VERIFICATION_SUCCESS = "VERIFICATION_SUCCESS"
    VERIFICATION_FAILED = "VERIFICATION_FAILED"
    VERIFICATION_LOCKED = "VERIFICATION_LOCKED"

    # Payment events
    PAYMENT_PREPARED = "PAYMENT_PREPARED"
    PAYMENT_AUTHORIZED = "PAYMENT_AUTHORIZED"
    PAYMENT_DENIED = "PAYMENT_DENIED"
    PAYMENT_COMPLETED = "PAYMENT_COMPLETED"

    # Policy events
    POLICY_VIOLATION = "POLICY_VIOLATION"
    TOOL_BLOCKED = "TOOL_BLOCKED"
    TOOL_ALLOWED = "TOOL_ALLOWED"

    # Security events
    POTENTIAL_INJECTION = "POTENTIAL_INJECTION"
    SUSPICIOUS_ACTIVITY = "SUSPICIOUS_ACTIVITY"

    # Session events
    SESSION_START = "SESSION_START"
    SESSION_END = "SESSION_END"
    TRANSFER_TO_HUMAN = "TRANSFER_TO_HUMAN"


def log_security_event(
    event_type: str,
    session_id: str,
    details: dict[str, Any] | None = None,
    level: str = "INFO",
) -> None:
    """Log a security-relevant event.

    Args:
        event_type: Type of security event (use SecurityEventType constants)
        session_id: Call/session identifier
        details: Additional event details (will be JSON-encoded)
        level: Log level (INFO, WARNING, ERROR)
    """
    logger = _get_security_logger()

    # Sanitize details - remove PII
    safe_details = _redact_pii(details or {})

    # Build log message
    message = f"{event_type} | {session_id} | {json.dumps(safe_details)}"

    # Log at appropriate level
    log_level = getattr(logging, level.upper(), logging.INFO)
    logger.log(log_level, message)


def _redact_pii(details: dict[str, Any]) -> dict[str, Any]:
    """Redact PII from event details."""
    sensitive_keys = {
        "full_name",
        "name",
        "phone",
        "phone_last_4",
        "email",
        "ssn",
        "dob",
        "date_of_birth",
        "card_number",
        "account_number",
        "routing_number",
    }

    redacted = {}
    for key, value in details.items():
        if key.lower() in sensitive_keys:
            redacted[key] = "***REDACTED***"
        elif isinstance(value, dict):
            redacted[key] = _redact_pii(value)
        elif isinstance(value, str) and len(value) > 100:
            # Truncate long strings (like caller text)
            redacted[key] = value[:100] + "..."
        else:
            redacted[key] = value

    return redacted


# Convenience functions for common events


def log_verification_attempt(session_id: str, verification_type: str, attempt_number: int):
    """Log a verification attempt."""
    log_security_event(
        SecurityEventType.VERIFICATION_ATTEMPT,
        session_id,
        {"type": verification_type, "attempt": attempt_number},
    )


def log_verification_success(session_id: str, verification_type: str, customer_id: str):
    """Log successful verification."""
    log_security_event(
        SecurityEventType.VERIFICATION_SUCCESS,
        session_id,
        {"type": verification_type, "customer_id": customer_id},
    )


def log_verification_failed(
    session_id: str, verification_type: str, reason: str, attempt_number: int
):
    """Log failed verification attempt."""
    log_security_event(
        SecurityEventType.VERIFICATION_FAILED,
        session_id,
        {"type": verification_type, "reason": reason, "attempt": attempt_number},
        level="WARNING",
    )


def log_account_locked(session_id: str, total_attempts: int):
    """Log account lockout."""
    log_security_event(
        SecurityEventType.VERIFICATION_LOCKED,
        session_id,
        {"total_attempts": total_attempts, "action": "transfer_offered"},
        level="WARNING",
    )


def log_payment_event(
    session_id: str,
    event_type: str,
    amount: float | None = None,
    method: str | None = None,
    confirmation_number: str | None = None,
):
    """Log payment-related event."""
    details = {}
    if amount is not None:
        details["amount"] = amount
    if method:
        details["method"] = method
    if confirmation_number:
        details["confirmation"] = confirmation_number

    log_security_event(event_type, session_id, details)


def log_policy_violation(session_id: str, tool_name: str, violation_code: str, reason: str):
    """Log policy door violation."""
    log_security_event(
        SecurityEventType.POLICY_VIOLATION,
        session_id,
        {"tool": tool_name, "code": violation_code, "reason": reason},
        level="WARNING",
    )


def log_tool_access(session_id: str, tool_name: str, allowed: bool, reason: str | None = None):
    """Log tool access decision."""
    event_type = SecurityEventType.TOOL_ALLOWED if allowed else SecurityEventType.TOOL_BLOCKED
    details = {"tool": tool_name}
    if reason:
        details["reason"] = reason

    log_security_event(event_type, session_id, details)


def get_audit_log_path() -> Path:
    """Get the path to the security audit log file."""
    log_dir = Path(os.getenv("LOG_DIR", "logs"))
    return log_dir / "security_audit.log"


def read_recent_events(limit: int = 100) -> list[dict]:
    """Read recent security events from the log file.

    Returns parsed log entries for dashboard/monitoring.
    """
    log_path = get_audit_log_path()
    if not log_path.exists():
        return []

    events = []
    try:
        with open(log_path) as f:
            lines = f.readlines()

        # Parse last N lines
        for line in lines[-limit:]:
            try:
                # Parse: timestamp | level | event_type | session_id | details
                parts = line.strip().split(" | ")
                if len(parts) >= 4:
                    timestamp = parts[0]
                    level = parts[1]
                    rest = " | ".join(parts[2:])
                    # Parse event_type | session_id | details
                    event_parts = rest.split(" | ", 2)
                    if len(event_parts) >= 2:
                        events.append(
                            {
                                "timestamp": timestamp,
                                "level": level,
                                "event_type": event_parts[0],
                                "session_id": event_parts[1],
                                "details": json.loads(event_parts[2])
                                if len(event_parts) > 2
                                else {},
                            }
                        )
            except (json.JSONDecodeError, IndexError):
                continue  # Skip malformed entries

    except FileNotFoundError:
        pass

    return events
