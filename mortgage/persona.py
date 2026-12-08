"""Persona utilities for the AI Mortgage Advisor.

With the Supervisor-Subagent pattern, each agent has its own static instruction.
This module provides utilities for agent info and observer suggestions.

Agent structure:
- Sam (supervisor): Triage, routes to specialists
- Mac (sub-agent): Loan origination
- Ivy (sub-agent): Loan servicing

Policy is deliberately NOT in here — see policy.py.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

from google.adk.agents.readonly_context import ReadonlyContext

from mortgage import tools
from mortgage.personas.origination import AGENT_NAME as MAC_NAME
from mortgage.personas.servicing import AGENT_NAME as IVY_NAME
from mortgage.personas.servicing import OBSERVER_SUGGESTIONS_FORMAT
from mortgage.personas.triage import AGENT_NAME as SAM_NAME

# Default agent name for API (Sam is the supervisor)
AGENT_NAME = SAM_NAME


def get_call_state(ctx: ReadonlyContext | None):
    """Get the CallState for the current session."""
    if ctx is None:
        return None

    session_id = getattr(ctx, "session_id", None)
    if session_id is None:
        # Try to get from session object
        session = getattr(ctx, "session", None)
        if session:
            session_id = getattr(session, "id", None)

    if session_id:
        return tools.store.call(session_id)
    return None


def format_observer_suggestions(suggestions: list) -> str:
    """Format observer suggestions for injection into persona."""
    if not suggestions:
        return ""

    formatted = "\n".join(f"- {s}" for s in suggestions)
    return OBSERVER_SUGGESTIONS_FORMAT.format(suggestions=formatted)


def get_agent_info(ctx: ReadonlyContext | None = None) -> dict:
    """Get information about the current agent for UI display."""
    call_state = get_call_state(ctx)
    active_agent = call_state.active_agent if call_state else "sam"

    agent_info = {
        "sam": {"name": SAM_NAME, "role": "Customer Representative", "icon": "user-circle"},
        "mac": {"name": MAC_NAME, "role": "Mortgage Advisor", "icon": "user"},
        "ivy": {"name": IVY_NAME, "role": "Servicing Specialist", "icon": "headset"},
        # Legacy mappings
        "triage": {"name": SAM_NAME, "role": "Customer Representative", "icon": "user-circle"},
        "origination": {"name": MAC_NAME, "role": "Mortgage Advisor", "icon": "user"},
        "servicing": {"name": IVY_NAME, "role": "Servicing Specialist", "icon": "headset"},
    }

    info = agent_info.get(active_agent, agent_info["sam"])
    info["active_agent"] = active_agent

    if call_state:
        info["identity_strength"] = call_state.identity_strength
        info["verified"] = call_state.verified_customer_id is not None

    return info
