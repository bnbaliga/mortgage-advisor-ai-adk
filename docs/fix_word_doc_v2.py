#!/usr/bin/env python3
"""Fix Word document structure - comprehensive restructuring."""

from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
import re
import copy

def fix_document_comprehensive(doc_path, output_path):
    """Comprehensively restructure the document."""
    doc = Document(doc_path)

    # Step 1: Rename section headers and fix numbering
    section_mapping = {
        # Move Observability to become 3.5 (under Multi-Agent/Technical Architecture)
        '2.2 Observability and Monitoring': '3.5 Observability and Monitoring',

        # Cost Analysis section - fix the reversed numbering
        '11.4 Annual Savings Projection': '11.4 Annual Savings Projection',  # Keep as is
        '11.3 Cost Comparison': '11.3 Cost Comparison',  # Keep
        '11.2 Human Agent Cost (Industry Benchmarks)': '11.2 Human Agent Cost',
        '11.1 AI Cost Structure (Gemini Live API)': '11.1 AI Cost Structure',

        # Fix section 14.3 -> should be 12.x
        '14.3 API Endpoints': '12.1 API Endpoints',

        # Renumber sections 15 and 16 to 13 and 14
        '15. Framework Selection Criteria': '13. Framework Selection Criteria',
        '15.1 Evaluation Criteria': '13.1 Evaluation Criteria',
        '15.2 Framework Comparison': '13.2 Framework Comparison',
        '15.3 Decision: Google ADK': '13.3 Decision: Google ADK',
        '15.4 When to Choose Alternatives': '13.4 When to Choose Alternatives',

        '16. Automated Testing with Test Caller Agent': '14. Automated Testing',
        '16.1 Purpose': '14.1 Purpose',
        '16.2 Test Scenarios (6 Scenarios, Cost-Controlled)': '14.2 Test Scenarios',
        '16.3 Cost Controls': '14.3 Cost Controls',
        '16.4 Usage': '14.4 Usage',
        '16.5 Langfuse Verification': '14.5 Langfuse Verification',
    }

    # Apply the mapping
    for para in doc.paragraphs:
        text = para.text.strip()
        for old, new in section_mapping.items():
            if text.startswith(old) or text == old:
                para.text = para.text.replace(old, new)
                break

    # Save the document
    doc.save(output_path)
    print(f"Document saved to: {output_path}")

    # Verify the structure
    print("\n=== Verification ===")
    doc2 = Document(output_path)
    for i, para in enumerate(doc2.paragraphs):
        text = para.text.strip()
        if not text:
            continue
        if re.match(r'^\d+\.\s+', text) or re.match(r'^\d+\.\d+\s+', text):
            style = para.style.name if para.style else 'Normal'
            print(f'[{i}] {text[:80]}')

if __name__ == "__main__":
    input_path = 'HomeFirst_AI_Documentation_Fixed.docx'
    output_path = '/tmp/claude/HomeFirst_AI_Documentation_v2.docx'
    fix_document_comprehensive(input_path, output_path)
