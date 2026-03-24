"""
Musical sheet as a Word document (.docx).

Contains: piano keyboard image at top, then INTRO / VERSE 1 / CHORUS / etc.
with note sequences (same content as the PDF musical sheet).
"""

from pathlib import Path
from typing import List


def render_musical_sheet_docx(
    notes: List[dict],
    out_docx: str,
    title: str = "How to play — Piano",
    notes_per_line: int = 10,
) -> None:
    """
    Generate a Word document (.docx) as the musical sheet:
    - Title
    - Piano keyboard image
    - Sectioned play guide (INTRO, VERSE 1, CHORUS, VERSE 2, OUTRO) with note lines.
    """
    try:
        from docx import Document
        from docx.shared import Inches
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        import io
    except ImportError:
        raise ImportError("python-docx is required for DOCX output. Install: pip install python-docx")

    from play_guide import format_play_guide_sections
    from play_guide_pdf import get_keyboard_image_bytes

    doc = Document()
    doc.add_heading(title, level=0)
    doc.add_paragraph(
        "Musical sheet — use the keyboard below to find each key. "
        "Follow each section and play the notes in order (left to right)."
    )

    # Keyboard image
    try:
        img_bytes = get_keyboard_image_bytes()
        doc.add_picture(io.BytesIO(img_bytes), width=Inches(6.5))
    except Exception as e:
        doc.add_paragraph(f"[Piano keyboard image could not be generated: {e}]")

    doc.add_paragraph()  # spacing
    sectioned_text = format_play_guide_sections(notes, notes_per_line=notes_per_line)

    # Sectioned play guide: section headers as bold, note lines as normal
    for line in sectioned_text.split("\n"):
        line = line.rstrip()
        if not line:
            continue
        if line.endswith(":") and line[:-1].replace(" ", "").isalnum():
            # Section header (e.g. INTRO:, VERSE 1:, CHORUS:)
            p = doc.add_paragraph()
            p.add_run(line).bold = True
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        else:
            doc.add_paragraph(line, style="Normal")

    doc.save(out_docx)
    print(f"Saved musical sheet DOCX: {out_docx}")
