"""Generate Capstone Presentation for HomeFirst AI Mortgage Advisor."""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.util import Emu
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import nsmap
from pptx.dml.color import RGBColor

# Create presentation with widescreen aspect ratio
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# Color scheme
PRIMARY_BLUE = RGBColor(0, 82, 147)  # Deep blue
ACCENT_GREEN = RGBColor(0, 128, 83)  # Success green
LIGHT_GRAY = RGBColor(240, 240, 240)
DARK_TEXT = RGBColor(50, 50, 50)
WHITE = RGBColor(255, 255, 255)


def add_title_slide(title, subtitle=""):
    """Add a title slide with consistent styling."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank layout

    # Add blue header bar
    header = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(2.5))
    header.fill.solid()
    header.fill.fore_color.rgb = PRIMARY_BLUE
    header.line.fill.background()

    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.6), Inches(12.3), Inches(1))
    tf = title_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(44)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.LEFT

    # Subtitle
    if subtitle:
        sub_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.6), Inches(12.3), Inches(0.8))
        tf = sub_box.text_frame
        p = tf.paragraphs[0]
        p.text = subtitle
        p.font.size = Pt(24)
        p.font.color.rgb = RGBColor(200, 220, 240)
        p.alignment = PP_ALIGN.LEFT

    return slide


def add_content_slide(title, bullet_points, notes=""):
    """Add a content slide with bullet points."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank layout

    # Add header bar
    header = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(1.2))
    header.fill.solid()
    header.fill.fore_color.rgb = PRIMARY_BLUE
    header.line.fill.background()

    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(12.3), Inches(0.7))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = WHITE

    # Content area
    content_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.5), Inches(12.3), Inches(5.5))
    tf = content_box.text_frame
    tf.word_wrap = True

    for i, point in enumerate(bullet_points):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()

        if isinstance(point, tuple):
            # Main bullet with sub-bullets
            p.text = "• " + point[0]
            p.font.size = Pt(22)
            p.font.color.rgb = DARK_TEXT
            p.space_after = Pt(6)
            for sub in point[1]:
                p = tf.add_paragraph()
                p.text = "    ◦ " + sub
                p.font.size = Pt(18)
                p.font.color.rgb = RGBColor(80, 80, 80)
                p.space_after = Pt(4)
        else:
            p.text = "• " + point
            p.font.size = Pt(22)
            p.font.color.rgb = DARK_TEXT
            p.space_after = Pt(10)

    # Add slide notes
    if notes:
        slide.notes_slide.notes_text_frame.text = notes

    return slide


def add_architecture_slide(title, description, components):
    """Add a slide with architecture components."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # Header
    header = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(1.2))
    header.fill.solid()
    header.fill.fore_color.rgb = PRIMARY_BLUE
    header.line.fill.background()

    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(12.3), Inches(0.7))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = WHITE

    # Description
    desc_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.4), Inches(12.3), Inches(0.8))
    tf = desc_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = description
    p.font.size = Pt(18)
    p.font.color.rgb = RGBColor(100, 100, 100)

    # Architecture components in boxes
    start_y = 2.3
    box_height = 1.0
    box_width = 3.8
    gap = 0.3

    for i, (comp_title, comp_desc) in enumerate(components):
        col = i % 3
        row = i // 3
        x = 0.5 + col * (box_width + gap)
        y = start_y + row * (box_height + gap)

        box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(box_width), Inches(box_height))
        box.fill.solid()
        box.fill.fore_color.rgb = RGBColor(240, 248, 255)
        box.line.color.rgb = PRIMARY_BLUE

        text_box = slide.shapes.add_textbox(Inches(x + 0.1), Inches(y + 0.1), Inches(box_width - 0.2), Inches(box_height - 0.2))
        tf = text_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = comp_title
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = PRIMARY_BLUE

        p = tf.add_paragraph()
        p.text = comp_desc
        p.font.size = Pt(12)
        p.font.color.rgb = DARK_TEXT

    return slide


def add_metrics_slide(title, metrics):
    """Add a slide with key metrics."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # Header
    header = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(1.2))
    header.fill.solid()
    header.fill.fore_color.rgb = PRIMARY_BLUE
    header.line.fill.background()

    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(12.3), Inches(0.7))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = WHITE

    # Metrics in cards
    card_width = 2.8
    gap = 0.4
    start_x = 0.5
    start_y = 1.6

    for i, (metric_value, metric_label) in enumerate(metrics):
        col = i % 4
        row = i // 4
        x = start_x + col * (card_width + gap)
        y = start_y + row * 2.2

        # Card background
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(card_width), Inches(1.8))
        card.fill.solid()
        card.fill.fore_color.rgb = ACCENT_GREEN if row == 0 else PRIMARY_BLUE
        card.line.fill.background()

        # Metric value
        val_box = slide.shapes.add_textbox(Inches(x), Inches(y + 0.3), Inches(card_width), Inches(0.8))
        tf = val_box.text_frame
        p = tf.paragraphs[0]
        p.text = metric_value
        p.font.size = Pt(36)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.alignment = PP_ALIGN.CENTER

        # Metric label
        label_box = slide.shapes.add_textbox(Inches(x), Inches(y + 1.1), Inches(card_width), Inches(0.5))
        tf = label_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = metric_label
        p.font.size = Pt(14)
        p.font.color.rgb = RGBColor(220, 240, 220)
        p.alignment = PP_ALIGN.CENTER

    return slide


# =============================================================================
# SLIDE 1: Capstone Project Overview
# =============================================================================
slide1 = add_title_slide(
    "HomeFirst AI: Voice-Powered Mortgage Advisor",
    "FDE Capstone Project | December 2026"
)

# Add project description to title slide
desc_box = slide1.shapes.add_textbox(Inches(0.5), Inches(3.2), Inches(12.3), Inches(3.5))
tf = desc_box.text_frame
tf.word_wrap = True

overview_points = [
    ("Business Problem", "Traditional mortgage call centers face high call volumes, inconsistent service quality, and compliance risks"),
    ("Project Objective", "Build an AI-powered voice assistant using Google ADK & Gemini Live API for real-time mortgage advisory"),
    ("Scope", "HELOC eligibility checks, loan servicing (payments, balance), regulatory compliance for TX/CA/FL"),
    ("Expected Outcomes", "Reduced call handling time, 100% compliance adherence, 24/7 customer support capability"),
]

for i, (label, text) in enumerate(overview_points):
    if i > 0:
        p = tf.add_paragraph()
    else:
        p = tf.paragraphs[0]
    p.text = f"• {label}: "
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = DARK_TEXT

    run = p.add_run()
    run.text = text
    run.font.bold = False
    p.space_after = Pt(12)


# =============================================================================
# SLIDE 2: Business Value & ROI
# =============================================================================
add_metrics_slide(
    "Business Value & ROI",
    [
        ("$0.08", "Target Cost/Call"),
        ("100%", "Compliance Rate"),
        ("24/7", "Availability"),
        ("3", "Specialized Agents"),
        ("28", "AI Tools"),
        ("230+", "Test Cases"),
        ("12", "Golden Scenarios"),
        ("<2s", "Response Latency"),
    ]
)

# Add additional slide for business elaboration
add_content_slide(
    "Business Value Deep Dive",
    [
        ("Problem Elaboration", [
            "Mortgage call centers handle 100K+ calls/month with 15-min avg handling time",
            "Compliance errors lead to regulatory fines ($10K-$1M per violation)",
            "Agent training costs $5K+ per representative, with 30% annual turnover"
        ]),
        ("Solution Approach", [
            "Voice-first AI with real-time regulatory compliance checking",
            "Policy Door pattern ensures 100% compliance before any action",
            "Multi-agent architecture enables specialized expertise"
        ]),
        ("Measurable Impact", [
            "Cost reduction: $2.50/call (human) → $0.08/call (AI) = 97% savings",
            "Compliance: Automated enforcement eliminates human error",
            "Scalability: Handle 10x volume without linear cost increase"
        ]),
    ],
    notes="Emphasize consulting mindset: understanding business requirements, recommending appropriate AI solution, and articulating measurable business value."
)


# =============================================================================
# SLIDE 3: Solution Architecture & Design
# =============================================================================
add_architecture_slide(
    "Solution Architecture",
    "Multi-Agent Voice AI System with Regulatory Compliance Framework",
    [
        ("Gemini Live API", "Real-time voice streaming, natural interruptions (barge-in), <2s latency"),
        ("Google ADK", "Agent orchestration, sub_agents pattern, transfer tools"),
        ("Policy Door", "before_tool_callback enforcement, compliance rules validation"),
        ("Sam (Triage)", "Initial greeting, need assessment, routes to specialists"),
        ("Mac (Origination)", "HELOC eligibility, rate estimates, new loan applications"),
        ("Ivy (Servicing)", "Balance inquiry, payments, autopay, account management"),
        ("Knowledge Base", "Product data, state regulations (TX/CA/FL), FAQs"),
        ("Langfuse", "Observability, tracing, cost tracking, debugging"),
        ("FastAPI + WebSocket", "Real-time bidirectional audio streaming"),
    ]
)

# Architecture decisions slide
add_content_slide(
    "Key Architectural Decisions",
    [
        ("Multi-Agent Pattern (ADR-001)", [
            "Supervisor-subagent pattern with ADK sub_agents",
            "Auto-generated transfer_to_mac() and transfer_to_ivy() tools",
            "Separation of concerns: triage, origination, servicing"
        ]),
        ("Policy Door Pattern (ADR-002)", [
            "Fail-closed design: unknown scenarios route to human",
            "before_tool_callback validates ALL tool calls",
            "Two-level verification: basic (balance) vs strong (payments)"
        ]),
        ("Voice-First Design (ADR-003)", [
            "Gemini Live native voices (Aoede default)",
            "Client-side barge-in for instant response",
            "Stateful sessions with conversation context"
        ]),
    ]
)


# =============================================================================
# SLIDE 4: Working Solution Demonstration
# =============================================================================
add_content_slide(
    "Working Solution Demo",
    [
        "Demo URL: http://localhost:8000 (tap microphone to talk)",
        ("Key Demo Scenarios", [
            "HELOC Eligibility: 'I'd like a HELOC on my Texas home'",
            "Balance Inquiry: 'What's my loan balance?' → triggers verification",
            "Payment Flow: 3-step authorization (prepare → authorize → confirm)",
            "State Compliance: Texas 80% LTV cap, primary residence only"
        ]),
        ("What to Observe", [
            "Natural voice interaction with interruption capability",
            "Automatic agent handoffs (Sam → Mac/Ivy)",
            "Real-time compliance checking (Policy Door logs)",
            "Langfuse traces showing tool calls and decisions"
        ]),
        ("Test Commands", [
            "uv run uvicorn mortgage.server:app --port 8000",
            "uv run python scripts/test_caller_agent.py --scenario heloc_eligible"
        ]),
    ],
    notes="LIVE DEMO: Show the voice UI, demonstrate a HELOC eligibility check, show the Langfuse traces."
)


# =============================================================================
# SLIDE 5: Engineering Best Practices
# =============================================================================
add_content_slide(
    "Engineering Best Practices",
    [
        ("Code Quality & Standards", [
            "Ruff linter + formatter (PEP8 compliant)",
            "MyPy type checking for static analysis",
            "Pre-commit hooks for automated enforcement"
        ]),
        ("Testing Strategy (230+ tests)", [
            "Unit tests: Business logic, tool functions",
            "Policy tests: Compliance enforcement verification",
            "Golden scenarios: 12 end-to-end AI quality tests",
            "Guardrail tests: 30 injection detection tests"
        ]),
        ("Security Considerations", [
            "Input guardrails: Injection detection (threat levels)",
            "PII redaction: Automatic in security audit logs",
            "Verification: 3-attempt lockout with human escalation",
            "Gitleaks: Secret scanning in CI/CD"
        ]),
        ("CI/CD Pipeline", [
            "GitHub Actions: lint → typecheck → security → test → build",
            "Docker containerization for deployment",
            "Codecov integration for coverage tracking"
        ]),
    ]
)

# Performance slide
add_content_slide(
    "Scalability & Performance",
    [
        ("Performance Optimization", [
            "Async FastAPI with WebSocket for real-time streaming",
            "Stateless agent design enables horizontal scaling",
            "Cost tracking with configurable limits ($0.25 max/call)"
        ]),
        ("Observability Stack", [
            "Langfuse: Distributed tracing for all agent interactions",
            "OpenTelemetry: Metrics export for monitoring",
            "Security Audit Log: Dedicated log for compliance events"
        ]),
        ("Deployment Practices", [
            "Docker Compose for local development",
            "Dockerfile with multi-stage build",
            "Environment-based configuration (.env)"
        ]),
    ]
)


# =============================================================================
# SLIDE 6: Additional Features & Future Roadmap
# =============================================================================
add_content_slide(
    "Additional Features & Enhancements",
    [
        ("Implemented Beyond Initial Scope", [
            "Golden Test Framework: 12 scenarios for AI quality measurement",
            "Input Guardrails: Injection detection with threat classification",
            "Cost Tracking: Per-call cost calculation with alerting",
            "Security Audit: Dedicated logging with PII redaction"
        ]),
        ("Compliance Traceability", [
            "Complete mapping: Business Rule → Regulation → Test",
            "12 business rules (BR-01 to BR-12) fully traced",
            "TX Constitution, Reg Z, Reg E, PCI DSS coverage"
        ]),
        ("Evaluation Framework", [
            "Tool accuracy, response completeness metrics",
            "Disclaimer compliance checking",
            "Automated regression testing for AI behavior"
        ]),
    ]
)

# Future roadmap slide
add_content_slide(
    "Future Roadmap",
    [
        ("Phase 2: True Multi-Agent (Planned)", [
            "ADK sub_agents with separate agent instances",
            "Handoff packets for context transfer",
            "LO Agent: Support for licensed loan officers"
        ]),
        ("Scalability Opportunities", [
            "MCP Integration: Connect to LOS, CRM, pricing engines",
            "A2A Protocol: Standardized agent-to-agent communication",
            "Multi-language support via Gemini capabilities"
        ]),
        ("Potential Improvements", [
            "Sentiment analysis for customer satisfaction",
            "Predictive routing based on call patterns",
            "Integration with document processing (W-2, pay stubs)"
        ]),
    ]
)


# =============================================================================
# SLIDE 7: Key Takeaways & Path Forward
# =============================================================================
add_content_slide(
    "Key Takeaways: FDE in Practice",
    [
        ("Forward Deployed Engineering Applied", [
            "Embedded with business: Deep understanding of mortgage compliance",
            "Rapid iteration: Phase 1 single-agent → Phase 2 multi-agent",
            "Production-ready: 230+ tests, CI/CD, observability"
        ]),
        ("Value Delivered", [
            "97% cost reduction potential ($2.50 → $0.08 per call)",
            "100% compliance enforcement via Policy Door",
            "24/7 availability with sub-2-second response time"
        ]),
        ("Organizational Application", [
            "Pattern reusable: Policy Door for any regulated AI",
            "Framework transferable: ADK multi-agent for other domains",
            "Observability stack: Langfuse/OpenTelemetry for all AI projects"
        ]),
    ]
)

# Closing slide
closing = add_title_slide(
    "Thank You",
    "HomeFirst AI: Voice-Powered Mortgage Advisor"
)

# Add team info
info_box = closing.shapes.add_textbox(Inches(0.5), Inches(3.5), Inches(12.3), Inches(3))
tf = info_box.text_frame
tf.word_wrap = True

p = tf.paragraphs[0]
p.text = "FDE Capstone Project | December 2026"
p.font.size = Pt(24)
p.font.color.rgb = DARK_TEXT
p.alignment = PP_ALIGN.CENTER

p = tf.add_paragraph()
p.text = "\n"

p = tf.add_paragraph()
p.text = "GitHub: mortgage-advisor-ai-adk"
p.font.size = Pt(18)
p.font.color.rgb = RGBColor(100, 100, 100)
p.alignment = PP_ALIGN.CENTER

p = tf.add_paragraph()
p.text = "Demo: http://localhost:8000"
p.font.size = Pt(18)
p.font.color.rgb = RGBColor(100, 100, 100)
p.alignment = PP_ALIGN.CENTER

p = tf.add_paragraph()
p.text = "\nQuestions?"
p.font.size = Pt(28)
p.font.bold = True
p.font.color.rgb = PRIMARY_BLUE
p.alignment = PP_ALIGN.CENTER


# Save the presentation
output_path = "/Users/bnbaliga/Projects/Python/mortgage-advisor-ai-adk/docs/HomeFirst_AI_Capstone_Presentation.pptx"
prs.save(output_path)
print(f"Presentation saved to: {output_path}")
print(f"Total slides: {len(prs.slides)}")
