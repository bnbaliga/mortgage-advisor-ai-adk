#!/usr/bin/env python3
"""Update HomeFirst AI presentation with content from documentation and improved design."""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.util import Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import nsmap
from pptx.oxml import parse_xml
from pptx.dml.color import RGBColor as RgbColor
import copy

# Color scheme - Professional blue theme
PRIMARY_COLOR = RgbColor(0, 82, 147)      # Deep blue
SECONDARY_COLOR = RgbColor(0, 120, 212)   # Bright blue
ACCENT_COLOR = RgbColor(255, 165, 0)      # Orange accent
DARK_TEXT = RgbColor(33, 33, 33)          # Near black
LIGHT_BG = RgbColor(240, 248, 255)        # Alice blue
WHITE = RgbColor(255, 255, 255)
GRAY = RgbColor(128, 128, 128)

def set_shape_fill(shape, color):
    """Set solid fill color for a shape."""
    fill = shape.fill
    fill.solid()
    fill.fore_color.rgb = color

def set_text_style(paragraph, font_size=18, bold=False, color=DARK_TEXT, font_name="Arial"):
    """Apply consistent text styling."""
    for run in paragraph.runs:
        run.font.size = Pt(font_size)
        run.font.bold = bold
        run.font.color.rgb = color
        run.font.name = font_name

def add_title_shape(slide, title_text, subtitle_text=None):
    """Add a styled title bar to a slide."""
    # Title background bar
    title_bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0), Inches(0),
        Inches(13.33), Inches(1.2)
    )
    set_shape_fill(title_bar, PRIMARY_COLOR)
    title_bar.line.fill.background()

    # Title text
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(12), Inches(0.8))
    tf = title_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.font.name = "Arial"

    if subtitle_text:
        subtitle_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.9), Inches(12), Inches(0.3))
        tf = subtitle_box.text_frame
        p = tf.paragraphs[0]
        p.text = subtitle_text
        p.font.size = Pt(16)
        p.font.color.rgb = RgbColor(200, 220, 255)
        p.font.name = "Arial"

def add_accent_bar(slide, y_pos):
    """Add a small accent bar."""
    bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0.5), Inches(y_pos),
        Inches(0.8), Inches(0.08)
    )
    set_shape_fill(bar, ACCENT_COLOR)
    bar.line.fill.background()

def add_bullet_content(slide, items, start_y=1.6, font_size=16):
    """Add bullet point content to a slide."""
    content_box = slide.shapes.add_textbox(
        Inches(0.6), Inches(start_y),
        Inches(12), Inches(5.5)
    )
    tf = content_box.text_frame
    tf.word_wrap = True

    for i, item in enumerate(items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = f"• {item}"
        p.font.size = Pt(font_size)
        p.font.color.rgb = DARK_TEXT
        p.font.name = "Arial"
        p.space_after = Pt(10)

    return content_box

def add_two_column_layout(slide, left_title, left_items, right_title, right_items, start_y=1.8):
    """Create a two-column layout."""
    # Left column title
    left_title_box = slide.shapes.add_textbox(Inches(0.5), Inches(start_y), Inches(5.5), Inches(0.4))
    tf = left_title_box.text_frame
    p = tf.paragraphs[0]
    p.text = left_title
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = PRIMARY_COLOR

    # Left column content
    left_content = slide.shapes.add_textbox(Inches(0.5), Inches(start_y + 0.5), Inches(5.5), Inches(4.5))
    tf = left_content.text_frame
    tf.word_wrap = True
    for i, item in enumerate(left_items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = f"• {item}"
        p.font.size = Pt(14)
        p.font.color.rgb = DARK_TEXT
        p.space_after = Pt(6)

    # Right column title
    right_title_box = slide.shapes.add_textbox(Inches(7), Inches(start_y), Inches(5.5), Inches(0.4))
    tf = right_title_box.text_frame
    p = tf.paragraphs[0]
    p.text = right_title
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = PRIMARY_COLOR

    # Right column content
    right_content = slide.shapes.add_textbox(Inches(7), Inches(start_y + 0.5), Inches(5.5), Inches(4.5))
    tf = right_content.text_frame
    tf.word_wrap = True
    for i, item in enumerate(right_items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = f"• {item}"
        p.font.size = Pt(14)
        p.font.color.rgb = DARK_TEXT
        p.space_after = Pt(6)

def add_info_box(slide, text, x, y, width, height, bg_color=LIGHT_BG):
    """Add an info box with styled background."""
    box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(x), Inches(y),
        Inches(width), Inches(height)
    )
    set_shape_fill(box, bg_color)
    box.line.color.rgb = PRIMARY_COLOR
    box.line.width = Pt(1)

    # Add text
    text_box = slide.shapes.add_textbox(
        Inches(x + 0.2), Inches(y + 0.15),
        Inches(width - 0.4), Inches(height - 0.3)
    )
    tf = text_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(14)
    p.font.color.rgb = DARK_TEXT

def add_metric_box(slide, label, value, x, y, width=2.5, height=1.2):
    """Add a metric display box."""
    box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(x), Inches(y),
        Inches(width), Inches(height)
    )
    set_shape_fill(box, PRIMARY_COLOR)
    box.line.fill.background()

    # Value
    value_box = slide.shapes.add_textbox(
        Inches(x), Inches(y + 0.15),
        Inches(width), Inches(0.6)
    )
    tf = value_box.text_frame
    p = tf.paragraphs[0]
    p.text = value
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.CENTER

    # Label
    label_box = slide.shapes.add_textbox(
        Inches(x), Inches(y + 0.7),
        Inches(width), Inches(0.4)
    )
    tf = label_box.text_frame
    p = tf.paragraphs[0]
    p.text = label
    p.font.size = Pt(12)
    p.font.color.rgb = RgbColor(200, 220, 255)
    p.alignment = PP_ALIGN.CENTER

def clear_slide(slide):
    """Remove all shapes from a slide."""
    shapes_to_remove = list(slide.shapes)
    for shape in shapes_to_remove:
        sp = shape._element
        sp.getparent().remove(sp)

def create_presentation():
    """Create the updated presentation."""
    prs = Presentation('HomeFirst_AI_Capstone_Evaluation.pptx')

    # Set slide dimensions to 16:9
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)

    # === SLIDE 1: Title Slide ===
    slide = prs.slides[0]
    clear_slide(slide)

    # Full background gradient effect (using solid color for simplicity)
    bg = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0), Inches(0),
        Inches(13.33), Inches(7.5)
    )
    set_shape_fill(bg, PRIMARY_COLOR)
    bg.line.fill.background()

    # Accent shape
    accent = slide.shapes.add_shape(
        MSO_SHAPE.PARALLELOGRAM,
        Inches(-2), Inches(5),
        Inches(8), Inches(2.5)
    )
    set_shape_fill(accent, SECONDARY_COLOR)
    accent.line.fill.background()

    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(2.2), Inches(12), Inches(1.5))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    p.text = "HomeFirst AI"
    p.font.size = Pt(60)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.font.name = "Arial"

    # Subtitle
    subtitle_box = slide.shapes.add_textbox(Inches(0.5), Inches(3.5), Inches(12), Inches(0.6))
    tf = subtitle_box.text_frame
    p = tf.paragraphs[0]
    p.text = "Voice AI Mortgage Advisor"
    p.font.size = Pt(32)
    p.font.color.rgb = RgbColor(200, 220, 255)
    p.font.name = "Arial"

    # Tagline
    tag_box = slide.shapes.add_textbox(Inches(0.5), Inches(4.2), Inches(12), Inches(0.5))
    tf = tag_box.text_frame
    p = tf.paragraphs[0]
    p.text = "Capstone Project Evaluation | Built on Google ADK & Gemini Live API"
    p.font.size = Pt(18)
    p.font.color.rgb = RgbColor(180, 200, 230)
    p.font.name = "Arial"

    # Score badge
    badge = slide.shapes.add_shape(
        MSO_SHAPE.OVAL,
        Inches(10.5), Inches(1.5),
        Inches(2), Inches(2)
    )
    set_shape_fill(badge, ACCENT_COLOR)
    badge.line.fill.background()

    score_box = slide.shapes.add_textbox(Inches(10.5), Inches(2), Inches(2), Inches(1))
    tf = score_box.text_frame
    p = tf.paragraphs[0]
    p.text = "92/100"
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.CENTER

    # === SLIDE 2: Agenda ===
    slide = prs.slides[1]
    clear_slide(slide)
    add_title_shape(slide, "Agenda", "What we'll cover today")

    agenda_items = [
        ("1", "Product Overview", "Voice AI for mortgage origination & servicing"),
        ("2", "Multi-Agent Architecture", "Sam, Mac, and Ivy personas"),
        ("3", "Technical Deep Dive", "Policy Door, verification, payments"),
        ("4", "Cost Analysis", "99% cost reduction vs human agents"),
        ("5", "Demo & Best Practices", "Security, testing, observability"),
        ("6", "Q&A", "Quick reference for common questions"),
    ]

    for i, (num, title, desc) in enumerate(agenda_items):
        y = 1.8 + i * 0.9
        # Number circle
        circle = slide.shapes.add_shape(
            MSO_SHAPE.OVAL,
            Inches(0.6), Inches(y),
            Inches(0.5), Inches(0.5)
        )
        set_shape_fill(circle, SECONDARY_COLOR if i % 2 == 0 else ACCENT_COLOR)
        circle.line.fill.background()

        num_box = slide.shapes.add_textbox(Inches(0.6), Inches(y + 0.08), Inches(0.5), Inches(0.4))
        tf = num_box.text_frame
        p = tf.paragraphs[0]
        p.text = num
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.alignment = PP_ALIGN.CENTER

        # Title
        title_box = slide.shapes.add_textbox(Inches(1.4), Inches(y + 0.05), Inches(4), Inches(0.4))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(20)
        p.font.bold = True
        p.font.color.rgb = DARK_TEXT

        # Description
        desc_box = slide.shapes.add_textbox(Inches(5.5), Inches(y + 0.05), Inches(7), Inches(0.4))
        tf = desc_box.text_frame
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(16)
        p.font.color.rgb = GRAY

    # === SLIDE 3: Product Overview (was Evaluation Summary) ===
    slide = prs.slides[2]
    clear_slide(slide)
    add_title_shape(slide, "Product Overview", "HomeFirst AI: Voice-Powered Mortgage Platform")

    # Key metrics row
    add_metric_box(slide, "Voice Latency", "<500ms", 0.5, 1.6)
    add_metric_box(slide, "AI Personas", "3", 3.3, 1.6)
    add_metric_box(slide, "Tools Available", "28", 6.1, 1.6)
    add_metric_box(slide, "Cost per Call", "$0.02", 8.9, 1.6)
    add_metric_box(slide, "Test Coverage", "208+", 11.7, 1.6, width=1.5)

    # Description
    desc_box = slide.shapes.add_textbox(Inches(0.5), Inches(3.2), Inches(12), Inches(1))
    tf = desc_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "HomeFirst AI is a production-ready, voice-powered AI system built on Google Agent Development Kit (ADK) and Gemini Live API. It enables natural, conversational interactions for mortgage inquiries and loan servicing."
    p.font.size = Pt(16)
    p.font.color.rgb = DARK_TEXT

    # Key Features
    add_two_column_layout(
        slide,
        "Key Features",
        [
            "Multi-Agent System: Sam (triage), Mac (origination), Ivy (servicing)",
            "Voice-First: Native Gemini Live with barge-in support",
            "Policy Door: Every tool call validated for compliance",
            "Fail-Closed Design: Unknown states route to humans"
        ],
        "Business Value",
        [
            "24/7 availability for mortgage inquiries",
            "0.5-1% interest savings through AI automation",
            "99% cost reduction vs human agents",
            "100% accuracy on regulated test scenarios"
        ],
        start_y=4.0
    )

    # === SLIDE 4: Multi-Agent Architecture (was Consulting Mindset) ===
    slide = prs.slides[3]
    clear_slide(slide)
    add_title_shape(slide, "Multi-Agent Architecture", "Supervisor-Subagent Pattern with Seamless Handoffs")

    # Three agent boxes
    agents = [
        ("Sam", "Triage Agent", ["Initial greeting & routing", "Intent classification", "Quick general answers"], SECONDARY_COLOR),
        ("Mac", "Origination Specialist", ["HELOC eligibility (TX, CA, FL)", "Rate estimates + disclaimers", "Lead capture & LO transfer"], PRIMARY_COLOR),
        ("Ivy", "Servicing Specialist", ["Two-level verification", "Balance & payment history", "One-time payments + autopay"], RgbColor(0, 128, 128)),
    ]

    for i, (name, role, features, color) in enumerate(agents):
        x = 0.5 + i * 4.2

        # Box background
        box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(x), Inches(1.8),
            Inches(3.9), Inches(3.5)
        )
        set_shape_fill(box, LIGHT_BG)
        box.line.color.rgb = color
        box.line.width = Pt(2)

        # Name header
        header = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Inches(x), Inches(1.8),
            Inches(3.9), Inches(0.7)
        )
        set_shape_fill(header, color)
        header.line.fill.background()

        name_box = slide.shapes.add_textbox(Inches(x + 0.1), Inches(1.9), Inches(3.7), Inches(0.5))
        tf = name_box.text_frame
        p = tf.paragraphs[0]
        p.text = f"{name} - {role}"
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = WHITE

        # Features
        feat_box = slide.shapes.add_textbox(Inches(x + 0.2), Inches(2.7), Inches(3.5), Inches(2.4))
        tf = feat_box.text_frame
        tf.word_wrap = True
        for j, feat in enumerate(features):
            if j == 0:
                p = tf.paragraphs[0]
            else:
                p = tf.add_paragraph()
            p.text = f"✓ {feat}"
            p.font.size = Pt(14)
            p.font.color.rgb = DARK_TEXT
            p.space_after = Pt(8)

    # Architecture note
    note_box = slide.shapes.add_textbox(Inches(0.5), Inches(5.6), Inches(12), Inches(0.8))
    tf = note_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Architecture: Sam (supervisor) coordinates Mac and Ivy (sub-agents) using ADK's native sub_agents mechanism. ADK auto-generates transfer_to_mac() and transfer_to_ivy() tools for seamless routing with zero audio gaps."
    p.font.size = Pt(14)
    p.font.color.rgb = GRAY
    p.font.italic = True

    # === SLIDE 5: Technical Architecture (was Eliciting Requirements) ===
    slide = prs.slides[4]
    clear_slide(slide)
    add_title_shape(slide, "Technical Architecture", "Voice Processing Pipeline & Components")

    # Technical components in grid
    components = [
        ("Voice Pipeline", ["16 kHz mono PCM input", "24 kHz output for TTS", "Opus codec for browser", "<500ms end-to-end latency"]),
        ("Agent Framework", ["Google ADK orchestration", "FastAPI + WebSocket", "Async Python 3.11+", "uvloop for performance"]),
        ("Data Layer", ["SQLite servicing DB", "JSON config (products, rates)", "Regulation index (5 sources)"]),
        ("Security", ["Two-level verification", "3-step payment auth", "PII masking in logs", "Session-bound tokens"]),
    ]

    for i, (title, items) in enumerate(components):
        row = i // 2
        col = i % 2
        x = 0.5 + col * 6.3
        y = 1.6 + row * 2.8

        # Title
        title_box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(6), Inches(0.4))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = PRIMARY_COLOR

        # Items
        item_box = slide.shapes.add_textbox(Inches(x), Inches(y + 0.4), Inches(6), Inches(2))
        tf = item_box.text_frame
        tf.word_wrap = True
        for j, item in enumerate(items):
            if j == 0:
                p = tf.paragraphs[0]
            else:
                p = tf.add_paragraph()
            p.text = f"• {item}"
            p.font.size = Pt(14)
            p.font.color.rgb = DARK_TEXT

    # === SLIDE 6: Policy Door Pattern (was Technical Architecture score) ===
    slide = prs.slides[5]
    clear_slide(slide)
    add_title_shape(slide, "Policy Door Pattern", "Compliance Enforced in Code, Not Prompts")

    # Key insight box
    insight_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.5), Inches(1.6),
        Inches(12.3), Inches(0.8)
    )
    set_shape_fill(insight_box, RgbColor(255, 243, 224))
    insight_box.line.color.rgb = ACCENT_COLOR
    insight_box.line.width = Pt(2)

    insight_text = slide.shapes.add_textbox(Inches(0.7), Inches(1.75), Inches(12), Inches(0.5))
    tf = insight_text.text_frame
    p = tf.paragraphs[0]
    p.text = '💡 Key Insight: "If compliance requires verification before viewing a balance, that\'s enforced in middleware, not in the agent\'s instructions. This is auditable, testable, and guaranteed."'
    p.font.size = Pt(16)
    p.font.color.rgb = DARK_TEXT

    # Two columns for before/after
    add_two_column_layout(
        slide,
        "Before Callback (Validation)",
        [
            "Agent access control (Sam can't use payment tools)",
            "Input validation (state codes, credit scores, amounts)",
            "Verification level check (basic vs strong required)",
            "Lockout status check (3 failures = locked for call)"
        ],
        "After Callback (Enrichment)",
        [
            "Add required disclaimers to rate estimates",
            "Suggest loan officer transfer for complex cases",
            "Redact PII in audit logs",
            "Record action for compliance trail"
        ],
        start_y=2.8
    )

    # Bottom note
    note_box = slide.shapes.add_textbox(Inches(0.5), Inches(6.2), Inches(12), Inches(0.5))
    tf = note_box.text_frame
    p = tf.paragraphs[0]
    p.text = "Security: confirm_payment without a prepared payment or without explicit authorization is blocked by the policy door."
    p.font.size = Pt(14)
    p.font.color.rgb = GRAY
    p.font.italic = True

    # === SLIDE 7: Payment Authorization Flow ===
    slide = prs.slides[6]
    clear_slide(slide)
    add_title_shape(slide, "Payment Authorization Flow", "Three-Step Process for Transaction Safety")

    steps = [
        ("STEP 1", "PREPARE", "Caller states intent → Tool stages payment details → Sets pending_authorization flag", SECONDARY_COLOR),
        ("STEP 2", "READ-BACK", "Agent reads back all details → Amount, last 4 digits, method, date → Asks for authorization", PRIMARY_COLOR),
        ("STEP 3", "CONFIRM", "Caller verbally confirms 'yes' → confirm_payment(authorized=True) → Confirmation number provided", RgbColor(0, 128, 0)),
    ]

    for i, (step_num, step_name, desc, color) in enumerate(steps):
        y = 1.8 + i * 1.7

        # Step number badge
        badge = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(0.5), Inches(y),
            Inches(1.2), Inches(0.5)
        )
        set_shape_fill(badge, color)
        badge.line.fill.background()

        num_text = slide.shapes.add_textbox(Inches(0.5), Inches(y + 0.08), Inches(1.2), Inches(0.4))
        tf = num_text.text_frame
        p = tf.paragraphs[0]
        p.text = step_num
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.alignment = PP_ALIGN.CENTER

        # Step name
        name_text = slide.shapes.add_textbox(Inches(1.9), Inches(y), Inches(2), Inches(0.5))
        tf = name_text.text_frame
        p = tf.paragraphs[0]
        p.text = step_name
        p.font.size = Pt(20)
        p.font.bold = True
        p.font.color.rgb = color

        # Description
        desc_text = slide.shapes.add_textbox(Inches(1.9), Inches(y + 0.5), Inches(10), Inches(0.9))
        tf = desc_text.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(14)
        p.font.color.rgb = DARK_TEXT

    # Security note box
    sec_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.5), Inches(6.0),
        Inches(12.3), Inches(0.7)
    )
    set_shape_fill(sec_box, RgbColor(255, 235, 235))
    sec_box.line.color.rgb = RgbColor(200, 0, 0)

    sec_text = slide.shapes.add_textbox(Inches(0.7), Inches(6.15), Inches(12), Inches(0.5))
    tf = sec_text.text_frame
    p = tf.paragraphs[0]
    p.text = "🔒 Security: Card numbers captured via DTMF keypad only - NEVER by voice (PCI DSS compliance)"
    p.font.size = Pt(14)
    p.font.color.rgb = RgbColor(150, 0, 0)

    # === SLIDE 8: Identity Verification ===
    slide = prs.slides[7]
    clear_slide(slide)
    add_title_shape(slide, "Security & Identity Verification", "Two-Level Progressive Authentication")

    # Basic verification box
    basic_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.5), Inches(1.8),
        Inches(5.8), Inches(2.5)
    )
    set_shape_fill(basic_box, LIGHT_BG)
    basic_box.line.color.rgb = SECONDARY_COLOR
    basic_box.line.width = Pt(2)

    basic_header = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0.5), Inches(1.8),
        Inches(5.8), Inches(0.6)
    )
    set_shape_fill(basic_header, SECONDARY_COLOR)
    basic_header.line.fill.background()

    basic_title = slide.shapes.add_textbox(Inches(0.7), Inches(1.9), Inches(5), Inches(0.4))
    tf = basic_title.text_frame
    p = tf.paragraphs[0]
    p.text = "BASIC VERIFICATION"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = WHITE

    basic_content = slide.shapes.add_textbox(Inches(0.7), Inches(2.6), Inches(5.4), Inches(1.5))
    tf = basic_content.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Required for: Balance inquiries, payment history, account info"
    p.font.size = Pt(14)
    p.font.color.rgb = DARK_TEXT
    p = tf.add_paragraph()
    p.text = "• Full name on account"
    p.font.size = Pt(14)
    p = tf.add_paragraph()
    p.text = "• Last 4 digits of phone number"
    p.font.size = Pt(14)

    # Strong verification box
    strong_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(7), Inches(1.8),
        Inches(5.8), Inches(2.5)
    )
    set_shape_fill(strong_box, RgbColor(255, 243, 224))
    strong_box.line.color.rgb = ACCENT_COLOR
    strong_box.line.width = Pt(2)

    strong_header = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(7), Inches(1.8),
        Inches(5.8), Inches(0.6)
    )
    set_shape_fill(strong_header, ACCENT_COLOR)
    strong_header.line.fill.background()

    strong_title = slide.shapes.add_textbox(Inches(7.2), Inches(1.9), Inches(5), Inches(0.4))
    tf = strong_title.text_frame
    p = tf.paragraphs[0]
    p.text = "STRONG VERIFICATION"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = WHITE

    strong_content = slide.shapes.add_textbox(Inches(7.2), Inches(2.6), Inches(5.4), Inches(1.5))
    tf = strong_content.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Required for: Payments, autopay changes, sensitive ops"
    p.font.size = Pt(14)
    p.font.color.rgb = DARK_TEXT
    p = tf.add_paragraph()
    p.text = "• Date of birth"
    p.font.size = Pt(14)
    p = tf.add_paragraph()
    p.text = "• Approximate loan balance (within $5,000)"
    p.font.size = Pt(14)

    # Lockout protection
    lockout_title = slide.shapes.add_textbox(Inches(0.5), Inches(4.6), Inches(6), Inches(0.4))
    tf = lockout_title.text_frame
    p = tf.paragraphs[0]
    p.text = "Lockout Protection"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = PRIMARY_COLOR

    lockout_items = slide.shapes.add_textbox(Inches(0.5), Inches(5.0), Inches(12), Inches(1.5))
    tf = lockout_items.text_frame
    for i, item in enumerate(["3 failed attempts = account locked for the call", "Automatic transfer offered to human agent", "Security event logged for review"]):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = f"• {item}"
        p.font.size = Pt(14)
        p.font.color.rgb = DARK_TEXT

    # === SLIDE 9: Cost Analysis ===
    slide = prs.slides[8]
    clear_slide(slide)
    add_title_shape(slide, "Cost Analysis", "99% Cost Reduction vs Human Agents")

    # Comparison table header
    headers = ["Metric", "Human Agent", "AI Agent", "Improvement"]
    col_widths = [3, 3, 3, 3]

    # Header row
    for i, (header, width) in enumerate(zip(headers, col_widths)):
        x = 0.5 + sum(col_widths[:i])
        header_box = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Inches(x), Inches(1.6),
            Inches(width), Inches(0.5)
        )
        set_shape_fill(header_box, PRIMARY_COLOR)
        header_box.line.color.rgb = WHITE

        text_box = slide.shapes.add_textbox(Inches(x + 0.1), Inches(1.68), Inches(width - 0.2), Inches(0.4))
        tf = text_box.text_frame
        p = tf.paragraphs[0]
        p.text = header
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.alignment = PP_ALIGN.CENTER

    # Data rows
    data = [
        ("Cost per call", "$2.50", "$0.02", "99% reduction"),
        ("Calls per hour", "8-10", "Unlimited*", "N/A"),
        ("Availability", "Business hours", "24/7", "3x coverage"),
        ("Consistency", "Variable", "100% consistent", "Guaranteed"),
    ]

    for row_idx, row_data in enumerate(data):
        y = 2.1 + row_idx * 0.6
        bg_color = LIGHT_BG if row_idx % 2 == 0 else WHITE

        for col_idx, (cell_text, width) in enumerate(zip(row_data, col_widths)):
            x = 0.5 + sum(col_widths[:col_idx])
            cell_box = slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE,
                Inches(x), Inches(y),
                Inches(width), Inches(0.6)
            )
            set_shape_fill(cell_box, bg_color)
            cell_box.line.color.rgb = RgbColor(200, 200, 200)

            text_box = slide.shapes.add_textbox(Inches(x + 0.1), Inches(y + 0.15), Inches(width - 0.2), Inches(0.4))
            tf = text_box.text_frame
            p = tf.paragraphs[0]
            p.text = cell_text
            p.font.size = Pt(14)
            p.font.color.rgb = RgbColor(0, 128, 0) if col_idx == 3 else DARK_TEXT
            p.font.bold = col_idx == 3
            p.alignment = PP_ALIGN.CENTER

    # Annual savings projection
    savings_title = slide.shapes.add_textbox(Inches(0.5), Inches(4.8), Inches(6), Inches(0.4))
    tf = savings_title.text_frame
    p = tf.paragraphs[0]
    p.text = "Annual Savings Projection"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = PRIMARY_COLOR

    # Savings metrics
    metrics = [
        ("1K calls/mo", "$30K saved"),
        ("5K calls/mo", "$149K saved"),
        ("25K calls/mo", "$744K saved"),
    ]

    for i, (volume, savings) in enumerate(metrics):
        x = 0.5 + i * 4
        add_info_box(slide, f"{volume}\n{savings}", x, 5.3, 3.5, 1.0)

    # === SLIDE 10: Observability (was Best Practices Security) ===
    slide = prs.slides[9]
    clear_slide(slide)
    add_title_shape(slide, "Observability & Monitoring", "Langfuse Integration for LLM Tracing")

    add_two_column_layout(
        slide,
        "Trace Collection",
        [
            "OpenTelemetry Integration via OTLP protocol",
            "Session tracking with unique IDs per call",
            "Tool call logging with inputs/outputs",
            "Token usage by modality (audio vs text)"
        ],
        "Metrics Captured",
        [
            "Cost per call (Gemini API pricing)",
            "Voice response latency measurements",
            "Agent handoff patterns (Sam→Mac→Ivy)",
            "Verification success/failure rates"
        ],
        start_y=1.8
    )

    # Privacy controls
    privacy_title = slide.shapes.add_textbox(Inches(0.5), Inches(4.5), Inches(6), Inches(0.4))
    tf = privacy_title.text_frame
    p = tf.paragraphs[0]
    p.text = "Privacy Controls"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = PRIMARY_COLOR

    privacy_items = ["PII Redaction: name, phone, SSN, DOB automatically redacted", "Session-scoped: Traces isolated per call", "Configurable: Can disable via OTEL_SDK_DISABLED=true"]
    privacy_box = slide.shapes.add_textbox(Inches(0.5), Inches(4.9), Inches(12), Inches(1.5))
    tf = privacy_box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(privacy_items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = f"✓ {item}"
        p.font.size = Pt(14)
        p.font.color.rgb = DARK_TEXT

    # === SLIDE 11: Testing ===
    slide = prs.slides[10]
    clear_slide(slide)
    add_title_shape(slide, "Testing & Code Quality", "208+ Tests with Automated Test Caller Agent")

    # Test categories
    categories = [
        ("Unit Tests", "Policy validation, tool functionality, business rules"),
        ("Integration Tests", "Agent handoffs, session state, verification flows"),
        ("Test Caller Agent", "6 automated scenarios via WebSocket"),
        ("Pre-commit Hooks", "Ruff (lint), MyPy (types), Bandit (security), Gitleaks"),
    ]

    for i, (title, desc) in enumerate(categories):
        y = 1.8 + i * 1.2

        # Checkmark
        check_box = slide.shapes.add_textbox(Inches(0.5), Inches(y), Inches(0.5), Inches(0.5))
        tf = check_box.text_frame
        p = tf.paragraphs[0]
        p.text = "✓"
        p.font.size = Pt(24)
        p.font.color.rgb = RgbColor(0, 128, 0)

        # Title
        title_box = slide.shapes.add_textbox(Inches(1), Inches(y), Inches(4), Inches(0.4))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = PRIMARY_COLOR

        # Description
        desc_box = slide.shapes.add_textbox(Inches(1), Inches(y + 0.4), Inches(11), Inches(0.5))
        tf = desc_box.text_frame
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(14)
        p.font.color.rgb = GRAY

    # Test scenarios table
    scenarios_title = slide.shapes.add_textbox(Inches(0.5), Inches(5.6), Inches(6), Inches(0.4))
    tf = scenarios_title.text_frame
    p = tf.paragraphs[0]
    p.text = "Automated Test Scenarios: heloc_eligible, heloc_ineligible, balance_inquiry, payment_flow, autopay_setup, rate_estimate"
    p.font.size = Pt(12)
    p.font.color.rgb = GRAY
    p.font.italic = True

    # === SLIDE 12: Use Cases (was Q&A reference) ===
    slide = prs.slides[11]
    clear_slide(slide)
    add_title_shape(slide, "Use Cases & Status", "18 Use Cases Implemented in Phase 1")

    # Compact use case list
    use_cases = [
        ("UC-02", "HELOC Eligibility", "Built", "Mac"),
        ("UC-04", "Rate Estimate", "Built", "Mac"),
        ("UC-11", "Balance/Payoff", "Built", "Ivy"),
        ("UC-14", "One-Time Payment", "Built", "Ivy"),
        ("UC-13", "Autopay Setup", "Built", "Ivy"),
        ("UC-10", "Identity Verification", "Partial", "Ivy"),
    ]

    # Header
    headers = ["ID", "Use Case", "Status", "Agent"]
    col_widths = [1.5, 5, 2, 2]
    for i, (header, width) in enumerate(zip(headers, col_widths)):
        x = 0.5 + sum(col_widths[:i])
        header_box = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Inches(x), Inches(1.6),
            Inches(width), Inches(0.4)
        )
        set_shape_fill(header_box, PRIMARY_COLOR)
        header_box.line.color.rgb = WHITE

        text_box = slide.shapes.add_textbox(Inches(x + 0.1), Inches(1.65), Inches(width - 0.2), Inches(0.3))
        tf = text_box.text_frame
        p = tf.paragraphs[0]
        p.text = header
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = WHITE

    for row_idx, (uc_id, name, status, agent) in enumerate(use_cases):
        y = 2.0 + row_idx * 0.5
        bg_color = LIGHT_BG if row_idx % 2 == 0 else WHITE
        row_data = [uc_id, name, status, agent]

        for col_idx, (cell_text, width) in enumerate(zip(row_data, col_widths)):
            x = 0.5 + sum(col_widths[:col_idx])
            cell_box = slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE,
                Inches(x), Inches(y),
                Inches(width), Inches(0.5)
            )
            set_shape_fill(cell_box, bg_color)
            cell_box.line.color.rgb = RgbColor(200, 200, 200)

            text_box = slide.shapes.add_textbox(Inches(x + 0.1), Inches(y + 0.1), Inches(width - 0.2), Inches(0.3))
            tf = text_box.text_frame
            p = tf.paragraphs[0]
            p.text = cell_text
            p.font.size = Pt(12)
            if col_idx == 2:
                p.font.color.rgb = RgbColor(0, 128, 0) if status == "Built" else ACCENT_COLOR
                p.font.bold = True
            else:
                p.font.color.rgb = DARK_TEXT

    # Total count
    total_box = slide.shapes.add_textbox(Inches(0.5), Inches(5.2), Inches(10), Inches(0.4))
    tf = total_box.text_frame
    p = tf.paragraphs[0]
    p.text = "Total: 18 use cases | 14 Built | 4 Partial (pending compliance review)"
    p.font.size = Pt(14)
    p.font.color.rgb = GRAY

    # === SLIDE 13: Business Rules ===
    slide = prs.slides[12]
    clear_slide(slide)
    add_title_shape(slide, "Business Rules & Compliance", "12 Core Rules Enforced in Code")

    rules = [
        ("BR-01", "Texas HELOC allowed only on homestead, never investment"),
        ("BR-02", "Texas: no HELOC while existing home equity loan"),
        ("BR-03", "Texas: combined LTV at most 80%"),
        ("BR-07", "Every rate statement carries required disclaimer"),
        ("BR-09", "Basic verification before data; strong before payments"),
        ("BR-10", "No card number captured by voice (PCI DSS)"),
        ("BR-11", "Payments need read-back and explicit 'yes'"),
    ]

    for i, (rule_id, desc) in enumerate(rules):
        y = 1.6 + i * 0.7

        # Rule ID badge
        badge = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(0.5), Inches(y),
            Inches(0.9), Inches(0.4)
        )
        set_shape_fill(badge, PRIMARY_COLOR)
        badge.line.fill.background()

        id_text = slide.shapes.add_textbox(Inches(0.5), Inches(y + 0.05), Inches(0.9), Inches(0.3))
        tf = id_text.text_frame
        p = tf.paragraphs[0]
        p.text = rule_id
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.alignment = PP_ALIGN.CENTER

        # Description
        desc_text = slide.shapes.add_textbox(Inches(1.6), Inches(y + 0.05), Inches(11), Inches(0.4))
        tf = desc_text.text_frame
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(14)
        p.font.color.rgb = DARK_TEXT

    # Note
    note_box = slide.shapes.add_textbox(Inches(0.5), Inches(6.4), Inches(12), Inches(0.4))
    tf = note_box.text_frame
    p = tf.paragraphs[0]
    p.text = "Note: Rules BR-01 to BR-05 must be approved by compliance counsel before customer use."
    p.font.size = Pt(12)
    p.font.color.rgb = GRAY
    p.font.italic = True

    # === SLIDE 14: Framework Selection ===
    slide = prs.slides[13]
    clear_slide(slide)
    add_title_shape(slide, "Framework Selection: Why Google ADK?", "Evaluated 4 frameworks against 6 criteria")

    # Comparison table
    frameworks = [
        ("Google ADK", "Native Gemini Live", "sub_agents, transfer", "before/after hooks", "95%"),
        ("LangGraph", "No native", "Graph-based", "Custom middleware", "70%"),
        ("AutoGen", "No native", "Autonomous teams", "Custom", "65%"),
        ("CrewAI", "No native", "Role-based teams", "Limited", "60%"),
    ]

    headers = ["Framework", "Voice", "Multi-Agent", "Tool Callbacks", "Score"]
    col_widths = [2.3, 2.5, 2.5, 2.5, 1.5]

    for i, (header, width) in enumerate(zip(headers, col_widths)):
        x = 0.5 + sum(col_widths[:i])
        header_box = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Inches(x), Inches(1.6),
            Inches(width), Inches(0.4)
        )
        set_shape_fill(header_box, PRIMARY_COLOR)
        header_box.line.color.rgb = WHITE

        text_box = slide.shapes.add_textbox(Inches(x + 0.1), Inches(1.65), Inches(width - 0.2), Inches(0.3))
        tf = text_box.text_frame
        p = tf.paragraphs[0]
        p.text = header
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = WHITE

    for row_idx, row_data in enumerate(frameworks):
        y = 2.0 + row_idx * 0.5
        bg_color = RgbColor(230, 255, 230) if row_idx == 0 else (LIGHT_BG if row_idx % 2 == 1 else WHITE)

        for col_idx, (cell_text, width) in enumerate(zip(row_data, col_widths)):
            x = 0.5 + sum(col_widths[:col_idx])
            cell_box = slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE,
                Inches(x), Inches(y),
                Inches(width), Inches(0.5)
            )
            set_shape_fill(cell_box, bg_color)
            cell_box.line.color.rgb = RgbColor(200, 200, 200)

            text_box = slide.shapes.add_textbox(Inches(x + 0.1), Inches(y + 0.1), Inches(width - 0.2), Inches(0.3))
            tf = text_box.text_frame
            p = tf.paragraphs[0]
            p.text = cell_text
            p.font.size = Pt(11)
            p.font.color.rgb = RgbColor(0, 128, 0) if (row_idx == 0 and col_idx == 4) else DARK_TEXT
            p.font.bold = row_idx == 0

    # ADK advantages
    adv_title = slide.shapes.add_textbox(Inches(0.5), Inches(4.3), Inches(6), Inches(0.4))
    tf = adv_title.text_frame
    p = tf.paragraphs[0]
    p.text = "Why ADK Won"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = PRIMARY_COLOR

    advantages = ["Native Voice: Gemini Live API provides <500ms latency", "Supervisor-Subagent: Built-in with auto-generated transfer tools", "Policy Door: before/after callbacks for compliance", "GCP Native: Seamless Cloud Run deployment"]
    adv_box = slide.shapes.add_textbox(Inches(0.5), Inches(4.7), Inches(12), Inches(2))
    tf = adv_box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(advantages):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = f"✓ {item}"
        p.font.size = Pt(14)
        p.font.color.rgb = DARK_TEXT

    # === SLIDE 15: GCP Deployment ===
    slide = prs.slides[14]
    clear_slide(slide)
    add_title_shape(slide, "GCP Deployment Architecture", "Serverless Containers with Auto-Scaling")

    components = [
        ("Global Load Balancer", "SSL termination, WebSocket, DDoS protection"),
        ("Cloud Run", "0-100 instances, auto-scaling on CPU >70%"),
        ("Cloud SQL (PostgreSQL)", "Leads, payments, audit trails"),
        ("Cloud Memorystore", "Session state, rate limiting"),
        ("Secret Manager", "API keys, credentials"),
        ("Cloud Monitoring", "Metrics, alerts, dashboards"),
    ]

    for i, (name, desc) in enumerate(components):
        row = i // 2
        col = i % 2
        x = 0.5 + col * 6.3
        y = 1.8 + row * 1.6

        # Component box
        comp_box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(x), Inches(y),
            Inches(5.8), Inches(1.3)
        )
        set_shape_fill(comp_box, LIGHT_BG)
        comp_box.line.color.rgb = PRIMARY_COLOR

        # Name
        name_box = slide.shapes.add_textbox(Inches(x + 0.2), Inches(y + 0.15), Inches(5.4), Inches(0.4))
        tf = name_box.text_frame
        p = tf.paragraphs[0]
        p.text = name
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = PRIMARY_COLOR

        # Description
        desc_box = slide.shapes.add_textbox(Inches(x + 0.2), Inches(y + 0.55), Inches(5.4), Inches(0.6))
        tf = desc_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(12)
        p.font.color.rgb = GRAY

    # SLA targets
    sla_title = slide.shapes.add_textbox(Inches(0.5), Inches(6.5), Inches(12), Inches(0.4))
    tf = sla_title.text_frame
    p = tf.paragraphs[0]
    p.text = "SLA Targets: 99.9% uptime | <500ms P95 latency | <0.1% error rate | 15 min RTO"
    p.font.size = Pt(14)
    p.font.color.rgb = GRAY

    # === SLIDE 16: Thank You ===
    slide = prs.slides[15]
    clear_slide(slide)

    # Full background
    bg = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0), Inches(0),
        Inches(13.33), Inches(7.5)
    )
    set_shape_fill(bg, PRIMARY_COLOR)
    bg.line.fill.background()

    # Thank you text
    thanks_box = slide.shapes.add_textbox(Inches(0), Inches(2.5), Inches(13.33), Inches(1))
    tf = thanks_box.text_frame
    p = tf.paragraphs[0]
    p.text = "Thank You"
    p.font.size = Pt(60)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.CENTER

    # Questions
    q_box = slide.shapes.add_textbox(Inches(0), Inches(3.6), Inches(13.33), Inches(0.6))
    tf = q_box.text_frame
    p = tf.paragraphs[0]
    p.text = "Questions?"
    p.font.size = Pt(32)
    p.font.color.rgb = RgbColor(200, 220, 255)
    p.alignment = PP_ALIGN.CENTER

    # Contact/details
    details_box = slide.shapes.add_textbox(Inches(0), Inches(5), Inches(13.33), Inches(1))
    tf = details_box.text_frame
    p = tf.paragraphs[0]
    p.text = "HomeFirst AI | Built on Google ADK & Gemini Live API"
    p.font.size = Pt(16)
    p.font.color.rgb = RgbColor(180, 200, 230)
    p.alignment = PP_ALIGN.CENTER
    p = tf.add_paragraph()
    p.text = "Voice-First • Multi-Agent • Compliance in Code • 99% Cost Reduction"
    p.font.size = Pt(14)
    p.font.color.rgb = RgbColor(160, 180, 210)
    p.alignment = PP_ALIGN.CENTER

    # Save
    output_path = '/tmp/claude/HomeFirst_AI_Capstone_Evaluation_Updated.pptx'
    prs.save(output_path)
    print(f"Presentation updated and saved as '{output_path}'")

if __name__ == "__main__":
    create_presentation()
