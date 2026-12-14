# Architecture: Multi-Agent Voice System

> **Purpose**: This document describes the current production architecture using
> Google ADK's native `sub_agents` mechanism for multi-agent orchestration.

---

## Current Implementation: ADK Sub-Agents

The system uses **ADK's native sub_agents pattern** with a supervisor and two specialist agents:

```
┌─────────────────────────────────────────────────────────────┐
│                     Sam (Supervisor)                         │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │  Routes to: Mac or Ivy via transfer_to_X() tools        │ │
│  │  Tools: get_company_info, answer_faq, TRIAGE_TOOLS      │ │
│  └─────────────────────────────────────────────────────────┘ │
└───────────────────────┬─────────────────────────────────────┘
                        │
         ┌──────────────┴──────────────┐
         ▼                             ▼
┌─────────────────────┐    ┌─────────────────────┐
│   Mac (Sub-agent)   │    │   Ivy (Sub-agent)   │
│  ┌───────────────┐  │    │  ┌───────────────┐  │
│  │  Policy Door  │  │    │  │  Policy Door  │  │
│  └───────────────┘  │    │  └───────────────┘  │
│  13 Origination     │    │  16 Servicing       │
│  Tools              │    │  Tools              │
└─────────────────────┘    └─────────────────────┘
```

### Code Evidence

From `mortgage/agent.py`:
```python
# Sub-agents with their own tools and policy doors
mac_agent = Agent(
    model=_voice_model(),
    name="mac",
    description="Loan origination specialist...",
    instruction=MAC_INSTRUCTION,
    tools=ORIGINATION_TOOLS,
    before_tool_callback=mortgage_gate,
    after_tool_callback=audit,
)

ivy_agent = Agent(
    model=_voice_model(),
    name="ivy",
    description="Servicing specialist...",
    instruction=IVY_INSTRUCTION,
    tools=SERVICING_TOOLS,
    before_tool_callback=mortgage_gate,
    after_tool_callback=audit,
)

# Supervisor with sub_agents - ADK auto-generates transfer tools
root_agent = Agent(
    model=_voice_model(),
    name="sam",
    instruction=SAM_INSTRUCTION,
    tools=TRIAGE_TOOLS,
    sub_agents=[mac_agent, ivy_agent],  # ADK auto-generates transfer_to_mac(), transfer_to_ivy()
    before_tool_callback=mortgage_gate,
    after_tool_callback=audit,
)
```

---

## Key Architectural Characteristics

| Aspect | Implementation |
|--------|----------------|
| **Agent Count** | 3 ADK agents (Sam + Mac + Ivy) |
| **Routing** | ADK auto-generated `transfer_to_mac()`, `transfer_to_ivy()` tools |
| **Tool Access** | Each agent has only its own tools |
| **Policy Door** | `before_tool_callback` on every agent |
| **Context** | ADK manages handoff between agents |
| **Voice** | Gemini Live API with native voices |

---

## Agent Responsibilities

### Sam (Supervisor/Triage)
- Greets callers and understands their needs
- Routes to Mac for origination (new loans, HELOCs, rates)
- Routes to Ivy for servicing (payments, balance, account changes)
- 4 triage tools

### Mac (Origination Specialist)
- HELOC eligibility checks with state rules
- Rate estimates with required disclaimers
- Product comparisons
- Lead registration for loan officers
- 13 origination tools

### Ivy (Servicing Specialist)
- Identity verification (basic and strong)
- Balance and payoff inquiries
- Payment processing (3-step authorization)
- Autopay setup and management
- 16 servicing tools

---

## Policy Door Pattern

Every tool call passes through the policy door (`mortgage_gate`) which enforces:

1. **Agent Access**: Tools restricted to appropriate agent
2. **Verification Level**: Basic or strong verification required
3. **Lockout**: Account locked after 3 failed verification attempts
4. **Payment Authorization**: 3-step flow (prepare → readback → confirm)
5. **Input Validation**: Credit scores, LTV percentages, payment amounts
6. **Audit Trail**: All decisions logged

```python
async def mortgage_gate(tool, args, ctx):
    # Check verification level
    if tool.name in STRONG_VERIFICATION_TOOLS:
        if not call.verified_strong:
            return {"result": "blocked", "code": "need_strong_verification"}

    # Check lockout
    if call.locked:
        return {"result": "blocked", "code": "locked"}

    # Check payment authorization
    if tool.name == "confirm_payment":
        if not call.pending_authorization:
            return {"result": "blocked", "code": "no_pending_payment"}
        if not args.get("authorized"):
            return {"result": "blocked", "code": "not_authorized"}

    return None  # Allow tool execution
```

---

## Future Enhancements

| Enhancement | Description |
|-------------|-------------|
| **LO Agent** | New agent supporting licensed loan officers |
| **MCP Integration** | Connect to LOS, CRM, pricing engines |
| **Phone Channel** | Direct phone integration via Twilio |
| **Multi-language** | Spanish-language support via Gemini |

---

## Summary

The system uses **production-ready multi-agent architecture** with:
- ✅ ADK native `sub_agents` for agent orchestration
- ✅ Policy door on every agent for compliance
- ✅ 29 tools across 3 specialized agents
- ✅ Gemini Live for real-time voice
- ✅ 230+ tests including 12 golden eval scenarios

---

*Updated December 2026 to reflect current implementation.*
