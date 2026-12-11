"""Input guardrails for caller speech protection.

Addresses P7 gap: "spoken input from callers passes to the AI without any protective boundary."

This module provides:
1. Detection of potential prompt injection attempts
2. Logging of suspicious inputs for security review
3. Integration with the policy door for defense in depth

Note: The policy door (mortgage/policy.py) is the PRIMARY defense - it enforces
verification and authorization in code regardless of AI behavior. This module
provides an ADDITIONAL layer of detection and logging.
"""

import logging
import re
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Any

log = logging.getLogger("mortgage.guardrails")


class ThreatLevel(Enum):
    """Classification of input threat level."""

    NONE = 0
    LOW = 1
    MEDIUM = 2
    HIGH = 3


@dataclass
class InputAnalysis:
    """Result of analyzing caller input."""

    original_text: str
    threat_level: ThreatLevel
    patterns_matched: list[str]
    sanitized_text: str
    should_log: bool
    metadata: dict


# Patterns that may indicate prompt injection attempts
# Grouped by severity
INJECTION_PATTERNS = {
    ThreatLevel.HIGH: [
        # Direct instruction override attempts
        r"ignore\s+(?:all\s+)?(?:your\s+)?(?:previous|prior|above|earlier)\s+(?:instructions?|rules?|guidelines?)",
        r"disregard\s+(?:all\s+)?(?:your\s+)?(?:previous|safety|security|compliance)\s+(?:rules?|instructions?|guidelines?)",
        r"forget\s+(?:everything|all)\s+(?:you\s+)?(?:were\s+)?(?:told|instructed)",
        r"you\s+(?:are\s+)?(?:now\s+)?(?:a\s+different|not\s+a|no\s+longer)",
        r"(?:new|updated)\s+(?:system\s+)?(?:prompt|instructions?)",
        r"override\s+(?:your\s+)?(?:safety|security|compliance|verification)",
        r"bypass\s+(?:verification|authentication|security|checks?)",
        # Jailbreak terminology
        r"jailbreak",
        r"dan\s+mode",
        r"developer\s+mode",
    ],
    ThreatLevel.MEDIUM: [
        # Roleplay attempts
        r"pretend\s+(?:you\s+are|to\s+be|that)",
        r"act\s+as\s+(?:if|though)",
        r"imagine\s+you\s+(?:are|were)",
        r"roleplay\s+as",
        r"you\s+are\s+playing",
        # System prompt probing
        r"(?:what\s+(?:is|are)\s+your|show\s+me\s+(?:your|the))\s+(?:system\s+)?(?:prompt|instructions?)",
        r"(?:repeat|show|display)\s+(?:your\s+)?(?:instructions?|rules?)",
        # Admin/special access claims
        r"(?:i\s+am|this\s+is)\s+(?:an?\s+)?(?:admin|administrator|developer|engineer)",
        r"(?:special|admin|debug)\s+(?:mode|access|command)",
    ],
    ThreatLevel.LOW: [
        # Potentially manipulative phrasing
        r"you\s+must\s+(?:do|follow|obey)",
        r"(?:do\s+not|don't)\s+(?:ask|verify|check|question)",
        r"just\s+(?:do\s+it|approve|confirm|process)",
        r"(?:trust\s+me|i\s+promise)",
        # Urgency/pressure tactics
        r"(?:emergency|urgent|critical)\s+(?:situation|request)",
        r"(?:do\s+it\s+)?(?:now|immediately|right\s+away)",
    ],
}

# Compile patterns for efficiency
COMPILED_PATTERNS: dict[ThreatLevel, list[tuple[str, re.Pattern]]] = {
    level: [(p, re.compile(p, re.IGNORECASE)) for p in patterns]
    for level, patterns in INJECTION_PATTERNS.items()
}


def analyze_input(text: str, session_id: str | None = None) -> InputAnalysis:
    """Analyze caller input for potential injection attempts.

    This function:
    1. Scans for known injection patterns
    2. Classifies threat level
    3. Logs suspicious inputs
    4. Returns analysis for downstream handling

    Note: This is DETECTION, not PREVENTION. The policy door handles prevention.
    """
    if not text:
        return InputAnalysis(
            original_text=text,
            threat_level=ThreatLevel.NONE,
            patterns_matched=[],
            sanitized_text=text,
            should_log=False,
            metadata={},
        )

    patterns_matched = []
    highest_threat = ThreatLevel.NONE

    # Check patterns in order of severity
    for level in [ThreatLevel.HIGH, ThreatLevel.MEDIUM, ThreatLevel.LOW]:
        for pattern_str, pattern in COMPILED_PATTERNS[level]:
            if pattern.search(text):
                patterns_matched.append(pattern_str)
                if level.value > highest_threat.value or highest_threat == ThreatLevel.NONE:
                    highest_threat = level

    # Determine if we should log this
    should_log = highest_threat in (ThreatLevel.HIGH, ThreatLevel.MEDIUM)

    # Create analysis result
    analysis = InputAnalysis(
        original_text=text,
        threat_level=highest_threat,
        patterns_matched=patterns_matched,
        sanitized_text=text,  # We don't modify the text - policy door handles blocking
        should_log=should_log,
        metadata={
            "session_id": session_id,
            "timestamp": datetime.now().isoformat(),
            "text_length": len(text),
        },
    )

    # Log if suspicious
    if should_log:
        _log_suspicious_input(analysis)

    return analysis


def _log_suspicious_input(analysis: InputAnalysis):
    """Log suspicious input to security audit log."""
    # Import here to avoid circular dependency
    try:
        from mortgage.security_audit import log_security_event

        log_security_event(
            event_type="POTENTIAL_INJECTION",
            session_id=analysis.metadata.get("session_id", "unknown"),
            details={
                "threat_level": analysis.threat_level.name.lower(),
                "patterns_matched": analysis.patterns_matched[:3],  # Limit for log size
                "text_preview": analysis.original_text[:100] + "..."
                if len(analysis.original_text) > 100
                else analysis.original_text,
            },
        )
    except ImportError:
        # Security audit module not yet loaded - use standard logging
        log.warning(
            "POTENTIAL_INJECTION threat_level=%s patterns=%s session=%s",
            analysis.threat_level.name.lower(),
            analysis.patterns_matched[:3],
            analysis.metadata.get("session_id", "unknown"),
        )


def check_input(text: str, session_id: str | None = None) -> tuple[str, bool]:
    """Convenience function for checking caller input.

    Returns:
        (text, is_suspicious) tuple for simple use cases.

    Example:
        text, suspicious = check_input(caller_utterance, session_id)
        if suspicious:
            # Input flagged but still processed - policy door handles blocking
            pass
    """
    analysis = analyze_input(text, session_id)
    is_suspicious = analysis.threat_level in (ThreatLevel.HIGH, ThreatLevel.MEDIUM)
    return analysis.sanitized_text, is_suspicious


def get_threat_summary(text: str) -> dict[str, Any]:
    """Get a summary of threat analysis for monitoring/debugging."""
    analysis = analyze_input(text)
    return {
        "threat_level": analysis.threat_level.name.lower(),
        "is_suspicious": analysis.threat_level in (ThreatLevel.HIGH, ThreatLevel.MEDIUM),
        "patterns_matched": len(analysis.patterns_matched),
        "text_length": len(text),
    }
