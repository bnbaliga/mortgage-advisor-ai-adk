#!/usr/bin/env python3
"""Update documentation with Framework Selection Criteria and Test Caller sections."""

from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pptx import Presentation
from pptx.util import Inches as PptxInches, Pt as PptxPt
from pathlib import Path

DOCS_DIR = Path(__file__).parent.parent / "docs"

# New content to add
FRAMEWORK_CRITERIA_SECTION = """
15. Framework Selection Criteria

This section documents the decision criteria used to select Google Agent Development Kit (ADK) for HomeFirst AI.

15.1 Evaluation Criteria

The following criteria were used to evaluate agent development frameworks:

Criterion | Weight | Description
Voice Support | 25% | Native voice/audio streaming capabilities
Multi-Agent | 20% | Support for supervisor-subagent patterns
Tool Calling | 20% | Function calling with before/after callbacks
Streaming | 15% | Real-time bidirectional communication
Deployment | 10% | Cloud deployment options (Cloud Run, Vertex)
Ecosystem | 10% | Model support and integration options

15.2 Framework Comparison

Framework | Voice | Multi-Agent | Tool Callbacks | Streaming | Score
Google ADK | Native Gemini Live | sub_agents, transfer tools | before/after hooks | Native BIDI | 95%
LangGraph | No native | Graph-based cycles | Custom middleware | Text only | 70%
AutoGen | No native | Autonomous teams | Custom | Text only | 65%
CrewAI | No native | Role-based teams | Limited | Text only | 60%

15.3 Decision: Google ADK

Google ADK was selected because:
1. Native Voice: Gemini Live API provides <500ms voice-to-voice latency
2. Supervisor-Subagent: Built-in sub_agents with auto-generated transfer tools
3. Policy Door: before_tool_callback and after_tool_callback for compliance
4. GCP Native: Seamless Cloud Run and Vertex AI deployment
5. Session State: Context preserved across agent transfers

15.4 When to Choose Alternatives

LangGraph: Complex graph workflows with cycles, human-in-the-loop patterns
AutoGen: Autonomous code generation, research tasks
CrewAI: Role-based teams without voice requirements
Custom: Highly specialized requirements not met by frameworks
"""

TEST_CALLER_SECTION = """
16. Automated Testing with Test Caller Agent

HomeFirst AI includes an automated test caller agent that exercises key use cases and generates operational data for observability verification.

16.1 Purpose

The test caller agent:
- Simulates realistic caller scenarios via WebSocket
- Exercises both origination (Mac) and servicing (Ivy) flows
- Generates traces in Langfuse for verification
- Validates expected outcomes and tool calls

16.2 Test Scenarios (6 Scenarios, Cost-Controlled)

ID | Scenario | Agent | Key Tools Tested
heloc_eligible | HELOC eligibility (TX primary) | Mac | check_heloc_eligibility, get_rate_estimate
heloc_ineligible | HELOC rejection (TX investment) | Mac | check_heloc_eligibility
balance_inquiry | Balance with basic verification | Ivy | verify_customer, get_loan_balance
payment_flow | Payment with 3-step auth | Ivy | verify_customer_strong, prepare_payment, confirm_payment
autopay_setup | Autopay with strong verification | Ivy | verify_customer_strong, setup_autopay
rate_estimate | Rate estimate with disclaimer | Mac | get_rate_estimate, calculate_equity

16.3 Cost Controls

Control | Value | Purpose
Max calls per run | 6 | Limit total API cost
Max tokens per call | 25,000 | Prevent runaway conversations
Max duration per call | 180 seconds | Timeout long calls
Estimated cost per run | ~$0.50 | Budget for 6 text-mode calls

16.4 Usage

# Run all 6 test scenarios
uv run python scripts/test_caller_agent.py

# Run specific scenario
uv run python scripts/test_caller_agent.py --scenario heloc_eligible

# Verify in Langfuse
uv run python scripts/verify_langfuse.py

16.5 Langfuse Verification

After running tests, verify in Langfuse dashboard:
- Traces created for each call with session IDs
- Token usage tracked per turn (input/output)
- Tool calls logged with inputs/outputs
- Scores recorded (call_completion, conversation_depth)
- Cost estimates calculated correctly
"""


def update_docx():
    """Update the Word document with new sections."""
    docx_path = DOCS_DIR / "HomeFirst_AI_Documentation.docx"
    print(f"Updating {docx_path}...")

    doc = Document(docx_path)

    # Add Framework Selection Criteria section
    doc.add_page_break()

    # Section 15: Framework Selection Criteria
    h1 = doc.add_heading("15. Framework Selection Criteria", level=1)

    doc.add_paragraph(
        "This section documents the decision criteria used to select Google Agent Development Kit (ADK) for HomeFirst AI."
    )

    doc.add_heading("15.1 Evaluation Criteria", level=2)
    doc.add_paragraph(
        "The following criteria were used to evaluate agent development frameworks:"
    )

    # Criteria table
    table1 = doc.add_table(rows=7, cols=3)
    table1.style = 'Table Grid'
    headers1 = ["Criterion", "Weight", "Description"]
    data1 = [
        ["Voice Support", "25%", "Native voice/audio streaming capabilities"],
        ["Multi-Agent", "20%", "Support for supervisor-subagent patterns"],
        ["Tool Calling", "20%", "Function calling with before/after callbacks"],
        ["Streaming", "15%", "Real-time bidirectional communication"],
        ["Deployment", "10%", "Cloud deployment options (Cloud Run, Vertex)"],
        ["Ecosystem", "10%", "Model support and integration options"],
    ]
    for i, header in enumerate(headers1):
        table1.rows[0].cells[i].text = header
    for i, row_data in enumerate(data1):
        for j, cell_data in enumerate(row_data):
            table1.rows[i + 1].cells[j].text = cell_data

    doc.add_heading("15.2 Framework Comparison", level=2)

    # Comparison table
    table2 = doc.add_table(rows=5, cols=6)
    table2.style = 'Table Grid'
    headers2 = ["Framework", "Voice", "Multi-Agent", "Tool Callbacks", "Streaming", "Score"]
    data2 = [
        ["Google ADK", "Native Gemini Live", "sub_agents, transfer", "before/after hooks", "Native BIDI", "95%"],
        ["LangGraph", "No native", "Graph-based", "Custom middleware", "Text only", "70%"],
        ["AutoGen", "No native", "Autonomous teams", "Custom", "Text only", "65%"],
        ["CrewAI", "No native", "Role-based teams", "Limited", "Text only", "60%"],
    ]
    for i, header in enumerate(headers2):
        table2.rows[0].cells[i].text = header
    for i, row_data in enumerate(data2):
        for j, cell_data in enumerate(row_data):
            table2.rows[i + 1].cells[j].text = cell_data

    doc.add_heading("15.3 Decision: Google ADK", level=2)
    doc.add_paragraph("Google ADK was selected because:")
    reasons = [
        "Native Voice: Gemini Live API provides <500ms voice-to-voice latency",
        "Supervisor-Subagent: Built-in sub_agents with auto-generated transfer tools",
        "Policy Door: before_tool_callback and after_tool_callback for compliance",
        "GCP Native: Seamless Cloud Run and Vertex AI deployment",
        "Session State: Context preserved across agent transfers",
    ]
    for reason in reasons:
        doc.add_paragraph(reason, style='List Bullet')

    doc.add_heading("15.4 When to Choose Alternatives", level=2)
    alternatives = [
        ("LangGraph", "Complex graph workflows with cycles, human-in-the-loop patterns"),
        ("AutoGen", "Autonomous code generation, research tasks"),
        ("CrewAI", "Role-based teams without voice requirements"),
        ("Custom", "Highly specialized requirements not met by frameworks"),
    ]
    for name, use_case in alternatives:
        doc.add_paragraph(f"{name}: {use_case}", style='List Bullet')

    # Section 16: Test Caller Agent
    doc.add_page_break()
    doc.add_heading("16. Automated Testing with Test Caller Agent", level=1)

    doc.add_paragraph(
        "HomeFirst AI includes an automated test caller agent that exercises key use cases and generates operational data for observability verification."
    )

    doc.add_heading("16.1 Purpose", level=2)
    purposes = [
        "Simulates realistic caller scenarios via WebSocket",
        "Exercises both origination (Mac) and servicing (Ivy) flows",
        "Generates traces in Langfuse for verification",
        "Validates expected outcomes and tool calls",
    ]
    for purpose in purposes:
        doc.add_paragraph(purpose, style='List Bullet')

    doc.add_heading("16.2 Test Scenarios (6 Scenarios, Cost-Controlled)", level=2)

    # Scenarios table
    table3 = doc.add_table(rows=7, cols=4)
    table3.style = 'Table Grid'
    headers3 = ["ID", "Scenario", "Agent", "Key Tools Tested"]
    data3 = [
        ["heloc_eligible", "HELOC eligibility (TX primary)", "Mac", "check_heloc_eligibility, get_rate_estimate"],
        ["heloc_ineligible", "HELOC rejection (TX investment)", "Mac", "check_heloc_eligibility"],
        ["balance_inquiry", "Balance with basic verification", "Ivy", "verify_customer, get_loan_balance"],
        ["payment_flow", "Payment with 3-step auth", "Ivy", "prepare_payment, confirm_payment"],
        ["autopay_setup", "Autopay with strong verification", "Ivy", "verify_customer_strong, setup_autopay"],
        ["rate_estimate", "Rate estimate with disclaimer", "Mac", "get_rate_estimate, calculate_equity"],
    ]
    for i, header in enumerate(headers3):
        table3.rows[0].cells[i].text = header
    for i, row_data in enumerate(data3):
        for j, cell_data in enumerate(row_data):
            table3.rows[i + 1].cells[j].text = cell_data

    doc.add_heading("16.3 Cost Controls", level=2)

    # Cost controls table
    table4 = doc.add_table(rows=5, cols=3)
    table4.style = 'Table Grid'
    headers4 = ["Control", "Value", "Purpose"]
    data4 = [
        ["Max calls per run", "6", "Limit total API cost"],
        ["Max tokens per call", "25,000", "Prevent runaway conversations"],
        ["Max duration per call", "180 seconds", "Timeout long calls"],
        ["Estimated cost per run", "~$0.50", "Budget for 6 text-mode calls"],
    ]
    for i, header in enumerate(headers4):
        table4.rows[0].cells[i].text = header
    for i, row_data in enumerate(data4):
        for j, cell_data in enumerate(row_data):
            table4.rows[i + 1].cells[j].text = cell_data

    doc.add_heading("16.4 Usage", level=2)
    doc.add_paragraph("# Run all 6 test scenarios")
    doc.add_paragraph("uv run python scripts/test_caller_agent.py")
    doc.add_paragraph("")
    doc.add_paragraph("# Run specific scenario")
    doc.add_paragraph("uv run python scripts/test_caller_agent.py --scenario heloc_eligible")
    doc.add_paragraph("")
    doc.add_paragraph("# Verify in Langfuse")
    doc.add_paragraph("uv run python scripts/verify_langfuse.py")

    doc.add_heading("16.5 Langfuse Verification", level=2)
    doc.add_paragraph("After running tests, verify in Langfuse dashboard:")
    verifications = [
        "Traces created for each call with session IDs",
        "Token usage tracked per turn (input/output)",
        "Tool calls logged with inputs/outputs",
        "Scores recorded (call_completion, conversation_depth)",
        "Cost estimates calculated correctly",
    ]
    for v in verifications:
        doc.add_paragraph(v, style='List Bullet')

    doc.save(docx_path)
    print(f"  Added Framework Selection Criteria and Test Caller sections")


def update_pptx():
    """Update the PowerPoint with new slides."""
    pptx_path = DOCS_DIR / "HomeFirst_AI_Capstone_Evaluation.pptx"
    print(f"Updating {pptx_path}...")

    prs = Presentation(pptx_path)

    # Add Framework Selection slide
    slide_layout = prs.slide_layouts[1]  # Title and Content
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    title.text = "Framework Selection: Why Google ADK?"

    body = slide.shapes.placeholders[1]
    tf = body.text_frame
    tf.clear()

    p = tf.paragraphs[0]
    p.text = "Voice-First: Native Gemini Live API (<500ms latency)"
    p.level = 0

    items = [
        "Multi-Agent: Built-in supervisor-subagent pattern",
        "Policy Door: before/after tool callbacks for compliance",
        "GCP Native: Cloud Run, Vertex AI deployment",
        "Session State: Context preserved across transfers",
        "",
        "Alternatives Considered:",
        "  LangGraph (no voice), AutoGen (no voice), CrewAI (no voice)",
    ]
    for item in items:
        p = tf.add_paragraph()
        p.text = item
        p.level = 1 if item.startswith("  ") else 0

    # Add Test Caller Agent slide
    slide2 = prs.slides.add_slide(slide_layout)
    title2 = slide2.shapes.title
    title2.text = "Automated Testing: Test Caller Agent"

    body2 = slide2.shapes.placeholders[1]
    tf2 = body2.text_frame
    tf2.clear()

    p2 = tf2.paragraphs[0]
    p2.text = "6 Test Scenarios (Cost-Controlled)"
    p2.level = 0

    items2 = [
        "HELOC Eligibility (Pass/Fail cases)",
        "Balance Inquiry with Verification",
        "Payment Flow with 3-Step Authorization",
        "Autopay Setup with Strong Verification",
        "Rate Estimate with Disclaimers",
        "",
        "Cost Controls: Max 6 calls, $0.50 budget",
        "Langfuse: Full trace verification",
    ]
    for item in items2:
        p2 = tf2.add_paragraph()
        p2.text = item
        p2.level = 0

    prs.save(pptx_path)
    print(f"  Added 2 new slides")


if __name__ == "__main__":
    print("Updating documentation with Framework Selection and Test Caller sections...\n")
    update_docx()
    update_pptx()
    print("\nDone!")
