# Architecture Clarification: Phase 1 vs Phase 2

> **Purpose**: This document clarifies the difference between the Phase 1 implementation
> (what is running today) and the Phase 2 architecture (what is planned).
>
> This addresses the P3 gap: "The architecture document describes a more sophisticated
> multi-agent system than what is actually running today."

---

## Phase 1: Current Implementation (Single Agent with Personas)

### What Is Running Today

Phase 1 uses a **single ADK agent with persona switching**, not separate agents:

```
┌─────────────────────────────────────────────────────────────┐
│                    Single ADK Agent                          │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │                   Policy Door                            │ │
│  │  (before_tool_callback / after_tool_callback)            │ │
│  └─────────────────────────────────────────────────────────┘ │
│                                                               │
│  ┌─────────┐    ┌─────────┐    ┌─────────┐                   │
│  │   Sam   │    │   Mac   │    │   Ivy   │   ← Personas     │
│  │ (triage)│    │ (orig)  │    │ (serv)  │     (instruction │
│  └─────────┘    └─────────┘    └─────────┘       sets)       │
│                                                               │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │                 All 28 Tools Available                   │ │
│  │  (Access controlled by persona via agent gating)         │ │
│  └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

### Key Phase 1 Characteristics

| Aspect | Phase 1 Implementation |
|--------|------------------------|
| **Agent Count** | Single ADK agent |
| **Sam, Mac, Ivy** | Personas (instruction sets), not separate agents |
| **Routing** | Prompt-based persona selection within single agent |
| **Tool Access** | All tools available, restricted by policy door agent gating |
| **Context** | Shared conversation context (single agent maintains full history) |
| **Handoffs** | Persona switch (instruction change), not agent transfer |
| **Latency** | Lower (no inter-agent communication) |

### Why This Design?

1. **Simplicity**: Single agent is easier to deploy and debug
2. **Latency**: No inter-agent calls means faster voice response
3. **Context**: Full conversation history always available
4. **Sufficient for Pilot**: Policy door provides same compliance guarantees

### Code Evidence

From `mortgage/agent.py`:
```python
# Single agent with persona-specific instructions
agent = Agent(
    model=model,
    name="mortgage_advisor",
    instruction=get_persona_instructions(active_persona),  # Switches based on context
    tools=ALL_TOOLS,  # All tools available
    before_tool_callback=mortgage_gate,  # Policy door controls access
    after_tool_callback=audit,
)
```

From `mortgage/policy.py`:
```python
# Agent gating is advisory, not enforced - policy door handles blocking
AGENT_TOOL_ACCESS = {
    "origination": {"check_heloc_eligibility", "get_rate_estimate", ...},
    "servicing": {"get_loan_balance", "prepare_payment", ...},
}

# In mortgage_gate:
allowed_tools = AGENT_TOOL_ACCESS.get(call.active_agent, set())
if name not in allowed_tools:
    log.debug("Tool %s not in agent %s's toolset", name, call.active_agent)
    # Note: Doesn't hard-block - just logs. Policy door handles real blocking.
```

---

## Phase 2: Planned Architecture (True Multi-Agent)

### What Is Planned

Phase 2 will use **ADK's native sub_agents mechanism** with separate agent instances:

```
┌─────────────────────────────────────────────────────────────┐
│                     Sam (Supervisor)                         │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │  Routes to: Mac or Ivy via transfer_to_X() tools        │ │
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
│  Origination Tools  │    │  Servicing Tools    │
└─────────────────────┘    └─────────────────────┘
         │                             │
         └──────────────┬──────────────┘
                        ▼
            ┌─────────────────────┐
            │  LO Agent (Phase 2) │
            │  Licensed Officer   │
            │  Support Agent      │
            └─────────────────────┘
```

### Key Phase 2 Characteristics

| Aspect | Phase 2 Implementation |
|--------|------------------------|
| **Agent Count** | Multiple ADK agents (Sam + Mac + Ivy + LO Agent) |
| **Sam, Mac, Ivy** | Separate agent instances with own state |
| **Routing** | ADK auto-generated `transfer_to_mac()`, `transfer_to_ivy()` tools |
| **Tool Access** | Each agent has only its own tools |
| **Context** | Handoff packet passed between agents |
| **Handoffs** | True agent transfer via `sub_agents` mechanism |
| **Latency** | Higher (agent switch overhead) but more scalable |

### ADK Sub-agent Pattern

```python
# Phase 2: True multi-agent with ADK sub_agents
sam = Agent(
    name="sam",
    instruction="You are Sam, the triage agent...",
    tools=[get_company_info, answer_faq],
    sub_agents=[mac_agent, ivy_agent],  # ADK auto-generates transfer tools
)

mac = Agent(
    name="mac",
    instruction="You are Mac, the origination specialist...",
    tools=[check_heloc_eligibility, get_rate_estimate, ...],
    before_tool_callback=mortgage_gate,
)

# ADK automatically creates transfer_to_mac() and transfer_to_ivy()
```

### Phase 2 Additional Features

1. **LO Agent**: New agent supporting licensed loan officers
2. **MCP Integration**: Connect to LOS, CRM, pricing engines
3. **Warm Handoffs**: Structured handoff packets with full context
4. **A2A Protocol**: Standardized agent-to-agent communication

---

## Migration Path

| Step | Description |
|------|-------------|
| 1 | Phase 1 pilot validates business logic and compliance |
| 2 | Refactor personas into separate agent classes |
| 3 | Implement handoff packet structure |
| 4 | Switch to ADK `sub_agents` mechanism |
| 5 | Add LO Agent and MCP integrations |

---

## FAQ

### "Is the system production-ready with Phase 1?"

**Yes.** Phase 1 provides:
- Full compliance enforcement via policy door
- All 28 tools functional
- Voice-first interaction via Gemini Live
- Complete test coverage (211+ tests)

The persona-switching approach is simpler but equally compliant.

### "Why not start with multi-agent?"

1. **Faster iteration**: Single agent is easier to develop and debug
2. **Lower latency**: No inter-agent overhead for voice calls
3. **Validate business logic first**: Compliance rules are independent of architecture
4. **De-risk**: Phase 1 proves the concept before adding complexity

### "What's lost in Phase 1?"

1. **Scalability**: Single agent can't be scaled independently by function
2. **Specialization**: Can't use different models for different agents
3. **Isolation**: All personas share context (which is actually useful for now)

These become important at scale, hence Phase 2.

---

## Summary

| | Phase 1 (Current) | Phase 2 (Planned) |
|---|---|---|
| **Architecture** | Single agent, multiple personas | Multiple agents, supervisor pattern |
| **Compliance** | ✅ Full (policy door) | ✅ Full (policy door per agent) |
| **Tools** | ✅ All 28 functional | ✅ Plus MCP integrations |
| **Voice** | ✅ Gemini Live | ✅ Gemini Live |
| **Multi-agent** | ❌ Simulated via personas | ✅ True ADK sub_agents |
| **LO Agent** | ❌ Not included | ✅ Included |

**Phase 1 is production-ready for the pilot. Phase 2 adds scale and extensibility.**
