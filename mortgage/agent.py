"""Mortgage AI Agent: Supervisor-Subagent multi-agent pattern.

Uses Google ADK's native sub_agents mechanism:
- Sam (supervisor): Initial triage, routes to specialists
- Mac (sub-agent): Loan origination - new loans, refinancing, HELOCs
- Ivy (sub-agent): Loan servicing - payments, account management

ADK auto-generates transfer_to_mac() and transfer_to_ivy() tools for routing.

`adk web mortgage` starts the voice agent.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

from google.adk.agents import Agent
from google.adk.models import Gemini
from google.genai import types

from mortgage.personas.origination import MAC_INSTRUCTION
from mortgage.personas.servicing import IVY_INSTRUCTION
from mortgage.personas.triage import SAM_INSTRUCTION
from mortgage.policy import audit, mortgage_gate
from mortgage.servicing_tools import SERVICING_TOOLS
from mortgage.tools import ORIGINATION_TOOLS, TRIAGE_TOOLS

LIVE_MODEL = os.getenv("LIVE_MODEL", "gemini-3.1-flash-live-preview")
VOICE = os.getenv("MORTGAGE_VOICE") or os.getenv("LIVE_VOICE", "Aoede")


# Shared model configuration for voice
def _voice_model():
    return Gemini(
        model=LIVE_MODEL,
        speech_config=types.SpeechConfig(
            voice_config=types.VoiceConfig(
                prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=VOICE)
            )
        ),
    )


# ------------------------------------------------------------- Sub-Agents ---

mac_agent = Agent(
    model=_voice_model(),
    name="mac",
    description="Loan origination specialist - handles new loans, refinancing, HELOCs, rate questions, and eligibility checks. Transfer here when caller wants a new mortgage product.",
    instruction=MAC_INSTRUCTION,
    tools=ORIGINATION_TOOLS,
    before_tool_callback=mortgage_gate,
    after_tool_callback=audit,
)

ivy_agent = Agent(
    model=_voice_model(),
    name="ivy",
    description="Servicing specialist - handles existing loan questions, payments, autopay, balance inquiries, and account changes. Transfer here when caller has an existing loan with us.",
    instruction=IVY_INSTRUCTION,
    tools=SERVICING_TOOLS,
    before_tool_callback=mortgage_gate,
    after_tool_callback=audit,
)

# ------------------------------------------------------------- Supervisor ---

root_agent = Agent(
    model=_voice_model(),
    name="sam",
    description="Triage agent - greets callers, understands their needs, and routes to the right specialist.",
    instruction=SAM_INSTRUCTION,
    tools=TRIAGE_TOOLS,
    sub_agents=[mac_agent, ivy_agent],  # ADK auto-generates transfer tools
    before_tool_callback=mortgage_gate,
    after_tool_callback=audit,
)
