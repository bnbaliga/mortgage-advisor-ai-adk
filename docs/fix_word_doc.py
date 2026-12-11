#!/usr/bin/env python3
"""Fix Word document structure - remove sections and reorganize."""

from docx import Document
from docx.shared import Pt
import re

def analyze_document(doc_path):
    """Analyze document structure to understand section numbering."""
    doc = Document(doc_path)

    print("=== Document Structure Analysis ===\n")

    sections = []
    for i, para in enumerate(doc.paragraphs):
        text = para.text.strip()
        if not text:
            continue

        # Check for section patterns
        # Main section: "1. Introduction", "2. Scope", etc.
        main_match = re.match(r'^(\d+)\.\s+(.+)$', text)
        # Subsection: "1.1 Purpose", "2.1 Phase 1 Scope", etc.
        sub_match = re.match(r'^(\d+\.\d+)\s+(.+)$', text)
        # Heading style check
        style = para.style.name if para.style else "Normal"

        if main_match or sub_match or 'Heading' in style:
            match = main_match or sub_match
            if match:
                sections.append({
                    'index': i,
                    'number': match.group(1) if match else None,
                    'title': match.group(2) if match else text,
                    'text': text,
                    'style': style
                })
                print(f"[{i}] [{style}] {text}")
            elif 'Heading' in style:
                sections.append({
                    'index': i,
                    'number': None,
                    'title': text,
                    'text': text,
                    'style': style
                })
                print(f"[{i}] [{style}] {text}")

    return sections

def fix_document(doc_path, output_path):
    """Fix the document structure according to requirements."""
    doc = Document(doc_path)

    # Track paragraphs to delete (by index)
    paragraphs_to_delete = []

    # Find paragraphs to modify
    for i, para in enumerate(doc.paragraphs):
        text = para.text.strip()

        # Remove 1.5 Conventions section and its content
        if text.startswith('1.5 Conventions') or text == '1.5 Conventions':
            paragraphs_to_delete.append(i)
            # Mark following content until next section
            j = i + 1
            while j < len(doc.paragraphs):
                next_text = doc.paragraphs[j].text.strip()
                # Stop if we hit another main section or subsection like 1.6
                if re.match(r'^\d+\.\d*\s+', next_text) or re.match(r'^\d+\.\s+', next_text):
                    break
                paragraphs_to_delete.append(j)
                j += 1

        # Remove 1.6 Assumptions section and its content
        if text.startswith('1.6 Assumptions') or text == '1.6 Assumptions':
            paragraphs_to_delete.append(i)
            # Mark following content until next section
            j = i + 1
            while j < len(doc.paragraphs):
                next_text = doc.paragraphs[j].text.strip()
                # Stop if we hit section 2 or any new major section
                if re.match(r'^2\.\s+', next_text) or re.match(r'^\d+\.\s+', next_text):
                    break
                paragraphs_to_delete.append(j)
                j += 1

    # For renumbering, we need to track changes
    renumber_map = {}

    # Process paragraphs for text changes
    for para in doc.paragraphs:
        text = para.text.strip()

        # Change "2.2 Observability and Monitoring" section header to be part of Technical section
        # We'll mark it as "Technical Architecture: Observability and Monitoring"
        if '2.2 Observability and Monitoring' in text or text == 'Observability and Monitoring':
            # This will be renumbered later when we fix section numbers
            pass

        # Fix incorrect subsection numbers under Section 3 (Multi-Agent Architecture)
        # "2.1 Agent Personas" should be "3.1 Agent Personas"
        if text.startswith('2.1 Agent Personas'):
            para.text = text.replace('2.1 Agent Personas', '3.1 Agent Personas')
        elif text.startswith('2.2 Components'):
            para.text = text.replace('2.2 Components', '3.2 Components')
        elif text.startswith('2.3 Tool Catalogue'):
            para.text = text.replace('2.3 Tool Catalogue', '3.3 Tool Catalogue')
        elif text.startswith('2.1 Technical Architecture Details'):
            para.text = text.replace('2.1 Technical Architecture Details', '3.4 Technical Architecture Details')

        # Fix Policy Door subsections (should be 4.x not 3.x)
        elif text.startswith('3.1 Before Callback'):
            para.text = text.replace('3.1 Before Callback', '4.1 Before Callback')
        elif text.startswith('3.2 After Callback'):
            para.text = text.replace('3.2 After Callback', '4.2 After Callback')

        # Fix Use Cases subsections (should be 5.x not 4.x)
        elif text.startswith('4.1 Use Case Summary'):
            para.text = text.replace('4.1', '5.1')
        elif text.startswith('4.2 Key Use Case'):
            para.text = text.replace('4.2', '5.2')
        elif text.startswith('4.3 Key Use Case'):
            para.text = text.replace('4.3', '5.3')

        # Fix Functional Requirements subsections (should be 6.x not 5.x)
        elif re.match(r'^5\.[1-4]\s+', text):
            new_text = re.sub(r'^5\.(\d)', r'6.\1', text)
            para.text = new_text

        # Fix Business Rules - should be section 7 (no subsections to fix)

        # Fix Payment Auth - should be section 8

        # Fix Security subsections (should be 9.x not 8.x)
        elif re.match(r'^8\.[1-4]\s+', text):
            new_text = re.sub(r'^8\.(\d)', r'9.\1', text)
            para.text = new_text

        # Fix Non-Functional subsections (should be 10.x not 9.x)
        elif re.match(r'^9\.[1-4]\s+', text):
            new_text = re.sub(r'^9\.(\d)', r'10.\1', text)
            para.text = new_text

        # Fix Cost Analysis subsections (should be 11.x not 10.x)
        elif re.match(r'^10\.[1-4]\s+', text):
            new_text = re.sub(r'^10\.(\d)', r'11.\1', text)
            para.text = new_text

    # Delete marked paragraphs (in reverse order to maintain indices)
    paragraphs_to_delete = sorted(set(paragraphs_to_delete), reverse=True)
    for idx in paragraphs_to_delete:
        if idx < len(doc.paragraphs):
            p = doc.paragraphs[idx]._element
            p.getparent().remove(p)

    # Save the modified document
    doc.save(output_path)
    print(f"\nDocument saved to: {output_path}")

if __name__ == "__main__":
    import os

    doc_path = 'HomeFirst_AI_Documentation.docx'
    output_path = '/tmp/claude/HomeFirst_AI_Documentation_Fixed.docx'

    print("Analyzing document structure first...\n")
    analyze_document(doc_path)

    print("\n\nFixing document...\n")
    fix_document(doc_path, output_path)
