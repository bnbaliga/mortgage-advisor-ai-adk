# Compliance Traceability Matrix

This document maps each business rule to its regulatory source and the test(s) that verify compliance.

> **Purpose**: Enables auditors to easily verify which test validates each regulatory requirement.
> This addresses the P2 gap: "acceptance criteria are written at the scenario level rather than per business rule."

---

## Business Rules to Test Mapping

| Rule ID | Regulation | Requirement | Test File | Test Function(s) | Status |
|---------|------------|-------------|-----------|------------------|--------|
| **BR-01** | TX Const. Art. XVI §50 | Texas HELOC only on homestead, not investment | `test_mortgage_rules.py` | `test_tx_rental_ineligible`, `test_tx_investment_ineligible` | ✅ Verified |
| **BR-02** | TX Const. Art. XVI §50 | No HELOC while existing home equity loan | `test_mortgage_rules.py` | `test_tx_primary_with_cashout_ineligible_with_alternatives` | ✅ Verified |
| **BR-03** | TX Const. Art. XVI §50 | Texas max 80% CLTV | `test_mortgage_rules.py` | `test_tx_primary_eligible_with_max_heloc` | ✅ Verified |
| **BR-06** | HomeFirst Policy | Unknown state routes to loan officer | `test_mortgage_rules.py` | `test_ny_no_rules_needs_review`, `test_new_york_normalizes_to_ny_needs_review` | ✅ Verified |
| **BR-07** | Reg Z Advertising | Rate estimate includes disclaimer | `test_mortgage_policy.py` | `test_disclaimer_added_to_rate_estimate_without_one`, `test_existing_disclaimer_preserved` | ✅ Verified |
| **BR-09** | Security Policy | Basic verification before account data | `test_servicing_policy.py` | `test_get_loan_balance_blocked_without_verification`, `test_get_loan_balance_allowed_with_basic_verification` | ✅ Verified |
| **BR-09** | Security Policy | Strong verification before transactions | `test_servicing_policy.py` | `test_change_payment_date_blocked_with_only_basic`, `test_change_payment_date_allowed_with_strong` | ✅ Verified |
| **BR-09** | Security Policy | Lockout after 3 failed attempts | `test_mortgage_policy.py` | `test_identity_tool_blocked_when_locked`, `test_non_identity_tool_allowed_when_locked` | ✅ Verified |
| **BR-10** | PCI DSS | Card capture via DTMF only, not voice | `test_servicing_policy.py` | `test_all_strong_tools_require_verification` (includes secure_card_capture tools) | ✅ Verified |
| **BR-11** | Reg E / Policy | Payment requires explicit authorization | `test_servicing_policy.py` | `test_confirm_payment_blocked_without_pending`, `test_confirm_payment_blocked_without_authorization_flag`, `test_confirm_payment_allowed_when_authorized` | ✅ Verified |
| **BR-12** | Servicing Policy | Due date between 1st and 28th | `test_servicing_tools.py` | `test_change_payment_date_valid_days` | ✅ Verified |

---

## Test File Summary

### `tests/test_mortgage_rules.py`
**Coverage**: BR-01, BR-02, BR-03, BR-06
**Purpose**: HELOC eligibility rules, state regulations, property use normalization

Key test cases:
- Texas investment property denial (BR-01)
- Texas existing cash-out restriction (BR-02)
- Texas 80% CLTV cap (BR-03)
- States without rules route to loan officer (BR-06)

### `tests/test_mortgage_policy.py`
**Coverage**: BR-07, BR-09 (lockout)
**Purpose**: Policy door enforcement - before/after callbacks

Key test cases:
- Rate estimate disclaimer injection (BR-07)
- Identity lockout after 3 failures (BR-09)
- Input validation for credit score and LTV

### `tests/test_servicing_policy.py`
**Coverage**: BR-09, BR-10, BR-11
**Purpose**: Servicing tool access control and verification requirements

Key test cases:
- Basic verification for balance inquiries (BR-09)
- Strong verification for payments/changes (BR-09)
- Payment confirmation requires authorization flag (BR-11)
- Agent tool access restrictions

### `tests/test_servicing_tools.py`
**Coverage**: BR-12, payment flows
**Purpose**: Servicing tool functionality and business logic

Key test cases:
- Payment date change validation (BR-12)
- Autopay setup/cancellation
- Payment method management

---

## Verification Commands

### Run All Compliance Tests
```bash
# Run all tests with coverage
uv run pytest tests/ -v --cov=mortgage --cov-report=term-missing

# Run only policy enforcement tests
uv run pytest tests/test_mortgage_policy.py tests/test_servicing_policy.py -v

# Run Texas regulation tests specifically
uv run pytest tests/test_mortgage_rules.py -v -k "tx"
```

### Verify Specific Business Rule

**BR-01 (Texas Investment Property)**:
```bash
uv run pytest tests/test_mortgage_rules.py::test_tx_investment_ineligible tests/test_mortgage_rules.py::test_tx_rental_ineligible -v
```

**BR-07 (Rate Disclaimer)**:
```bash
uv run pytest tests/test_mortgage_policy.py::TestAuditDisclaimer -v
```

**BR-09 (Verification Levels)**:
```bash
uv run pytest tests/test_servicing_policy.py::TestBasicVerificationRequired tests/test_servicing_policy.py::TestStrongVerificationRequired -v
```

**BR-11 (Payment Authorization)**:
```bash
uv run pytest tests/test_servicing_policy.py::TestPaymentConfirmation -v
```

---

## Audit Evidence

### Sample Test Output for BR-01
```
tests/test_mortgage_rules.py::test_tx_investment_ineligible PASSED
  - Calls: check_heloc_eligibility("TX", "investment")
  - Asserts: result["eligible"] is False
  - Asserts: "investment properties" in issues
  - Regulatory Cite: Texas Constitution Article XVI Section 50
```

### Sample Test Output for BR-11
```
tests/test_servicing_policy.py::test_confirm_payment_blocked_without_authorization_flag PASSED
  - Setup: pending_authorization = {"amount": 923.33}
  - Calls: mortgage_gate(confirm_payment, {"authorized": False})
  - Asserts: result["code"] == "not_authorized"
  - Regulatory Cite: Reg E explicit consent requirement
```

---

## Regulatory Source Documents

| Regulation | Full Name | Sections Referenced |
|------------|-----------|---------------------|
| TX Const. Art. XVI §50 | Texas Constitution, Article XVI, Section 50 | Home equity lending restrictions |
| Reg Z | Truth in Lending Act (Regulation Z) | Advertising requirements, rate disclosures |
| Reg E | Electronic Fund Transfer Act (Regulation E) | Payment authorization requirements |
| PCI DSS | Payment Card Industry Data Security Standard | Card data handling (Section 3.2, 4.1) |
| SAFE Act | Secure and Fair Enforcement for Mortgage Licensing Act | Loan originator licensing requirements |

---

## Continuous Compliance

### Pre-commit Hooks
All compliance tests run automatically on every commit via pre-commit hooks configured in `.pre-commit-config.yaml`.

### CI/CD Pipeline
The GitHub Actions workflow (`.github/workflows/`) includes:
1. All unit tests including policy enforcement
2. Coverage threshold enforcement (>80%)
3. Static analysis (Ruff, MyPy, Bandit)

### Monitoring
Production compliance is monitored via:
- Langfuse traces capturing all tool calls and policy decisions
- Security audit log for verification events
- `/metrics` endpoint for policy violation rates
