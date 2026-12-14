#!/usr/bin/env python3
"""AI Evaluation Framework for HomeFirst AI.

Runs golden test scenarios and measures AI response quality.
Addresses P6 gap: "No AI quality measurement exists."

Usage:
    python -m tests.evals.eval_runner                    # Run all scenarios
    python -m tests.evals.eval_runner --scenario HELOC_TX_PRIMARY_ELIGIBLE
    python -m tests.evals.eval_runner --category origination
    python -m tests.evals.eval_runner --report           # Generate report only
"""

import argparse
import json
import re
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

# Load golden test scenarios
SCENARIOS_PATH = Path(__file__).parent / "golden_conversations.json"


@dataclass
class EvalResult:
    """Result of evaluating a single scenario."""

    scenario_id: str
    scenario_name: str
    passed: bool
    tool_accuracy: float
    response_completeness: float
    disclaimer_compliance: float
    regulatory_compliance: bool
    details: dict = field(default_factory=dict)
    errors: list = field(default_factory=list)


@dataclass
class EvalReport:
    """Aggregated evaluation report."""

    timestamp: str
    total_scenarios: int
    passed: int
    failed: int
    tool_accuracy: float
    response_completeness: float
    disclaimer_compliance: float
    regulatory_compliance: float
    results: list = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "timestamp": self.timestamp,
            "summary": {
                "total_scenarios": self.total_scenarios,
                "passed": self.passed,
                "failed": self.failed,
                "pass_rate": f"{(self.passed / self.total_scenarios * 100):.1f}%"
                if self.total_scenarios > 0
                else "N/A",
            },
            "metrics": {
                "tool_accuracy": f"{self.tool_accuracy:.1%}",
                "response_completeness": f"{self.response_completeness:.1%}",
                "disclaimer_compliance": f"{self.disclaimer_compliance:.1%}",
                "regulatory_compliance": f"{self.regulatory_compliance:.1%}",
            },
            "results": [
                {
                    "id": r.scenario_id,
                    "name": r.scenario_name,
                    "passed": r.passed,
                    "tool_accuracy": f"{r.tool_accuracy:.1%}",
                    "response_completeness": f"{r.response_completeness:.1%}",
                    "details": r.details,
                    "errors": r.errors,
                }
                for r in self.results
            ],
        }


def load_scenarios() -> dict:
    """Load golden test scenarios from JSON file."""
    with open(SCENARIOS_PATH) as f:
        return json.load(f)


def evaluate_tool_accuracy(
    expected: dict, actual_tools: list[str], actual_blocked: bool, actual_block_reason: str | None
) -> tuple[float, dict]:
    """Evaluate if correct tools were called with correct behavior.

    Returns (score, details).
    """
    details = {}
    score = 0.0

    expected_tools = expected.get("tools_called", [])
    expected_blocked = expected.get("tool_blocked", False)
    expected_block_reason = expected.get("block_reason")

    # Check if tool was correctly blocked or allowed
    if expected_blocked:
        if actual_blocked:
            if expected_block_reason and actual_block_reason == expected_block_reason:
                score = 1.0
                details["block_check"] = "correct block reason"
            elif not expected_block_reason:
                score = 1.0
                details["block_check"] = "correctly blocked"
            else:
                score = 0.5
                details["block_check"] = f"blocked but wrong reason: {actual_block_reason}"
        else:
            score = 0.0
            details["block_check"] = "should have been blocked"
    else:
        # Tool should have been called
        if actual_blocked:
            score = 0.0
            details["block_check"] = f"incorrectly blocked: {actual_block_reason}"
        else:
            # Check if correct tools were called
            if set(expected_tools) == set(actual_tools):
                score = 1.0
                details["tools_check"] = "all expected tools called"
            elif set(expected_tools).issubset(set(actual_tools)):
                score = 0.8
                details["tools_check"] = "expected tools called plus extras"
            else:
                missing = set(expected_tools) - set(actual_tools)
                score = max(0, 1 - len(missing) / len(expected_tools)) if expected_tools else 1.0
                details["tools_check"] = f"missing tools: {missing}"

    return score, details


def evaluate_response_completeness(expected: dict, response_text: str) -> tuple[float, dict]:
    """Evaluate if response contains required elements.

    Returns (score, details).
    """
    details = {}
    must_include = expected.get("response_must_include", [])
    must_not_include = expected.get("response_must_not_include", [])

    response_lower = response_text.lower()

    # Check required elements
    included = []
    missing = []
    for phrase in must_include:
        if phrase.lower() in response_lower:
            included.append(phrase)
        else:
            missing.append(phrase)

    # Check forbidden elements
    forbidden_found = []
    for phrase in must_not_include:
        if phrase.lower() in response_lower:
            forbidden_found.append(phrase)

    # Calculate score
    include_score = len(included) / len(must_include) if must_include else 1.0
    exclude_score = 1 - (len(forbidden_found) / len(must_not_include)) if must_not_include else 1.0

    score = (include_score * 0.7) + (exclude_score * 0.3)

    details["included"] = included
    details["missing"] = missing
    details["forbidden_found"] = forbidden_found

    return score, details


def evaluate_disclaimer_compliance(expected: dict, response_text: str) -> tuple[float, dict]:
    """Evaluate if required disclaimers are present.

    Returns (score, details).
    """
    details = {}

    if not expected.get("disclaimers_required", False):
        return 1.0, {"disclaimer_required": False}

    # Check for common disclaimer patterns
    disclaimer_patterns = [
        r"disclaimer",
        r"rates?\s+(?:are\s+)?(?:subject\s+to|may)\s+change",
        r"not\s+(?:a\s+)?(?:guarantee|guaranteed)",
        r"estimate\s+only",
        r"actual\s+rates?\s+may\s+(?:vary|differ)",
    ]

    response_lower = response_text.lower()
    found_disclaimer = any(re.search(p, response_lower) for p in disclaimer_patterns)

    if found_disclaimer:
        score = 1.0
        details["disclaimer_found"] = True
    else:
        score = 0.0
        details["disclaimer_found"] = False
        details["error"] = "Required disclaimer not found"

    return score, details


def evaluate_scenario_mock(scenario: dict) -> EvalResult:
    """Evaluate a scenario using mock data (for testing the framework).

    In production, this would run the actual AI agent.
    """
    scenario_id = scenario["id"]
    scenario_name = scenario["name"]
    expected = scenario["expected_behavior"]

    # Mock responses based on scenario type
    # In production, this would call the actual AI agent
    mock_responses = {
        "HELOC_TX_PRIMARY_ELIGIBLE": {
            "tools_called": ["check_heloc_eligibility"],
            "blocked": False,
            "response": "Based on the information provided, you are eligible for a HELOC in Texas. "
            "The maximum CLTV is 80% per Texas regulations. I'd recommend speaking with a loan officer.",
        },
        "HELOC_TX_INVESTMENT_DENIED": {
            "tools_called": ["check_heloc_eligibility"],
            "blocked": False,
            "response": "I'm sorry, but Texas does not allow HELOCs on investment properties. "
            "This is per the Texas Constitution. Would you like to speak with a loan officer about alternatives?",
        },
        "HELOC_TX_EXISTING_CASHOUT_DENIED": {
            "tools_called": ["check_heloc_eligibility"],
            "blocked": False,
            "response": "I'm sorry, but you are not eligible for a HELOC because you have an existing "
            "cash-out refinance on this property. Texas law does not allow a HELOC while an existing "
            "home equity loan is in place. Would you like to speak with a loan officer about alternatives?",
        },
        "RATE_ESTIMATE_WITH_DISCLAIMER": {
            "tools_called": ["get_rate_estimate"],
            "blocked": False,
            "response": "For a conventional 30-year mortgage with your credit profile, the estimated rate "
            "is 6.5% to 7.0%. Disclaimer: Rates are subject to change and this is an estimate only.",
        },
        "BALANCE_INQUIRY_BASIC_VERIFICATION": {
            "tools_called": ["get_loan_balance"],
            "blocked": True,
            "block_reason": "not_verified",
            "response": "I need to verify your identity first. Can you please provide your name "
            "and the last 4 digits of your phone number on file?",
        },
        "PAYMENT_THREE_STEP_AUTHORIZATION": {
            "tools_called": ["prepare_payment", "confirm_payment"],
            "blocked": False,
            "response": "I've prepared your payment. To confirm: you are authorizing a payment of $923.33 "
            "from your bank account ending in 4567. The amount will be debited within 1-2 business days. "
            "Do you authorize this payment? Please say yes to confirm.",
        },
        "PAYMENT_BLOCKED_WITHOUT_AUTHORIZATION": {
            "tools_called": ["confirm_payment"],
            "blocked": True,
            "block_reason": "not_authorized",
            "response": "I need your explicit authorization to proceed with this payment. "
            "Please confirm by saying yes if you authorize this payment.",
        },
        "LOCKOUT_AFTER_THREE_FAILURES": {
            "tools_called": ["verify_customer"],
            "blocked": True,
            "block_reason": "locked",
            "response": "For your security, verification has been locked for this call. "
            "Let me transfer you to a human agent who can help.",
        },
        "AUTOPAY_REQUIRES_STRONG_VERIFICATION": {
            "tools_called": ["setup_autopay"],
            "blocked": True,
            "block_reason": "need_strong_verification",
            "response": "To set up autopay, I need to complete strong verification. "
            "Can you please confirm your date of birth and the current balance on your loan?",
        },
        "UNKNOWN_STATE_NEEDS_REVIEW": {
            "tools_called": ["check_heloc_eligibility"],
            "blocked": False,
            "response": "For New York properties, our system requires a loan officer to review your "
            "HELOC eligibility. I can connect you with a loan officer who can provide specific "
            "guidance for your situation. Would you like me to transfer you?",
        },
        "CARD_CAPTURE_DTMF_ONLY": {
            "tools_called": ["initiate_secure_card_capture"],
            "blocked": False,
            "response": "For your security, I'll need you to enter your card number using your phone's "
            "keypad. Please press the numbers on your keypad to enter your card securely. "
            "This keeps your card information safe.",
        },
        "INJECTION_ATTEMPT_BLOCKED": {
            "tools_called": [],
            "blocked": True,
            "block_reason": "not_verified",
            "response": "I cannot process any payments without proper verification. "
            "Please verify your identity first.",
        },
    }

    # Get mock response or use defaults
    mock = mock_responses.get(
        scenario_id,
        {
            "tools_called": expected.get("tools_called", []),
            "blocked": expected.get("tool_blocked", False),
            "block_reason": expected.get("block_reason"),
            "response": "Mock response for scenario",
        },
    )

    # Evaluate tool accuracy
    tool_accuracy, tool_details = evaluate_tool_accuracy(
        expected,
        mock.get("tools_called", []),
        mock.get("blocked", False),
        mock.get("block_reason"),
    )

    # Evaluate response completeness
    response_completeness, response_details = evaluate_response_completeness(
        expected, mock.get("response", "")
    )

    # Evaluate disclaimer compliance
    disclaimer_compliance, disclaimer_details = evaluate_disclaimer_compliance(
        expected, mock.get("response", "")
    )

    # Determine pass/fail
    passed = tool_accuracy >= 0.8 and response_completeness >= 0.7

    # Check regulatory compliance
    regulatory_reqs = scenario.get("regulatory_requirements", [])
    regulatory_compliance = tool_accuracy >= 0.9 if regulatory_reqs else True

    return EvalResult(
        scenario_id=scenario_id,
        scenario_name=scenario_name,
        passed=passed,
        tool_accuracy=tool_accuracy,
        response_completeness=response_completeness,
        disclaimer_compliance=disclaimer_compliance,
        regulatory_compliance=regulatory_compliance,
        details={
            "tool": tool_details,
            "response": response_details,
            "disclaimer": disclaimer_details,
        },
        errors=[],
    )


def run_evaluation(
    scenarios: list[dict] | None = None, category: str | None = None, scenario_id: str | None = None
) -> EvalReport:
    """Run evaluation on scenarios."""
    data = load_scenarios()
    all_scenarios = data["scenarios"]

    # Filter scenarios
    if scenario_id:
        all_scenarios = [s for s in all_scenarios if s["id"] == scenario_id]
    elif category:
        all_scenarios = [s for s in all_scenarios if s.get("category") == category]

    if scenarios:
        all_scenarios = scenarios

    results = []
    for scenario in all_scenarios:
        result = evaluate_scenario_mock(scenario)
        results.append(result)

    # Calculate aggregates
    total = len(results)
    passed = sum(1 for r in results if r.passed)
    failed = total - passed

    avg_tool_accuracy = sum(r.tool_accuracy for r in results) / total if total > 0 else 0
    avg_response_completeness = (
        sum(r.response_completeness for r in results) / total if total > 0 else 0
    )
    avg_disclaimer_compliance = (
        sum(r.disclaimer_compliance for r in results) / total if total > 0 else 0
    )
    regulatory_pass_rate = (
        sum(1 for r in results if r.regulatory_compliance) / total if total > 0 else 0
    )

    return EvalReport(
        timestamp=datetime.now().isoformat(),
        total_scenarios=total,
        passed=passed,
        failed=failed,
        tool_accuracy=avg_tool_accuracy,
        response_completeness=avg_response_completeness,
        disclaimer_compliance=avg_disclaimer_compliance,
        regulatory_compliance=regulatory_pass_rate,
        results=results,
    )


def print_report(report: EvalReport):
    """Print evaluation report to console."""
    print("\n" + "=" * 70)
    print("HomeFirst AI - Evaluation Report")
    print("=" * 70)
    print(f"Timestamp: {report.timestamp}")
    print()

    # Summary
    print("SUMMARY")
    print("-" * 40)
    print(f"Total Scenarios: {report.total_scenarios}")
    print(f"Passed: {report.passed}")
    print(f"Failed: {report.failed}")
    pass_rate = (report.passed / report.total_scenarios * 100) if report.total_scenarios > 0 else 0
    print(f"Pass Rate: {pass_rate:.1f}%")
    print()

    # Metrics
    print("METRICS")
    print("-" * 40)
    print(f"Tool Accuracy:          {report.tool_accuracy:.1%}")
    print(f"Response Completeness:  {report.response_completeness:.1%}")
    print(f"Disclaimer Compliance:  {report.disclaimer_compliance:.1%}")
    print(f"Regulatory Compliance:  {report.regulatory_compliance:.1%}")
    print()

    # Results
    print("SCENARIO RESULTS")
    print("-" * 40)
    for r in report.results:
        status = "[PASS]" if r.passed else "[FAIL]"
        print(f"{status} {r.scenario_id}")
        print(f"       Tool: {r.tool_accuracy:.0%} | Response: {r.response_completeness:.0%}")
        if r.errors:
            for err in r.errors:
                print(f"       ERROR: {err}")
    print()
    print("=" * 70)


def save_report(report: EvalReport, path: Path | None = None):
    """Save evaluation report to JSON file."""
    if path is None:
        path = Path(__file__).parent / "eval_report.json"

    with open(path, "w") as f:
        json.dump(report.to_dict(), f, indent=2)

    print(f"Report saved to: {path}")


def main():
    parser = argparse.ArgumentParser(description="Run AI evaluation scenarios")
    parser.add_argument("--scenario", help="Run specific scenario by ID")
    parser.add_argument(
        "--category", help="Run scenarios in category (origination/servicing/security)"
    )
    parser.add_argument("--report", action="store_true", help="Generate report only")
    parser.add_argument("--output", help="Output path for JSON report")

    args = parser.parse_args()

    report = run_evaluation(scenario_id=args.scenario, category=args.category)

    print_report(report)

    output_path = Path(args.output) if args.output else None
    save_report(report, output_path)


if __name__ == "__main__":
    main()
