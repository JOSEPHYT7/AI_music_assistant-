"""
Build full project documentation PDF: tech stack, libraries, models, workflow, and diagram.
Uses reportlab only. Run from project root: python docs/build_project_doc_pdf.py
Output: docs/Project_Documentation.pdf
"""
import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.platypus.flowables import Flowable
from reportlab.graphics.shapes import Drawing, Rect, String, Line
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.dirname(os.path.abspath(__file__))
OUT_PDF = os.path.join(DOCS, "Project_Documentation.pdf")


def register_font():
    try:
        pdfmetrics.registerFont(TTFont("Times", "times.ttf"))
        return "Times"
    except Exception:
        return "Helvetica"


def make_workflow_diagram():
    """Full workflow diagram: Frontend, API, Audio path, Lyrics path, Output."""
    d = Drawing(520, 280)
    # Row 0: User / Frontend
    d.add(Rect(10, 250, 120, 24, fillColor=colors.HexColor("#e3f2fd"), strokeColor=colors.HexColor("#1976d2")))
    d.add(String(30, 258, "User", fontSize=9))
    d.add(Rect(140, 250, 140, 24, fillColor=colors.HexColor("#e3f2fd"), strokeColor=colors.HexColor("#1976d2")))
    d.add(String(185, 258, "Frontend (React)", fontSize=9))
    d.add(Line(130, 262, 138, 262, strokeColor=colors.black))
    d.add(Line(280, 262, 350, 262, strokeColor=colors.black))
    # Backend API
    d.add(Rect(352, 250, 158, 24, fillColor=colors.HexColor("#fff3e0"), strokeColor=colors.HexColor("#e65100")))
    d.add(String(400, 258, "Backend API (FastAPI)", fontSize=9))
    # Branch: Audio vs Lyrics
    d.add(Line(431, 250, 431, 230, strokeColor=colors.black))
    d.add(String(415, 222, "Audio/MIDI", fontSize=8))
    d.add(String(435, 222, "Lyrics", fontSize=8))
    # Audio path (left column)
    y1 = 200
    d.add(Rect(20, y1, 90, 20, fillColor=colors.HexColor("#fce4ec"), strokeColor=colors.HexColor("#c2185b")))
    d.add(String(35, y1+5, "Load Audio", fontSize=8))
    d.add(Line(110, y1+10, 125, y1+10, strokeColor=colors.black))
    d.add(Rect(127, y1, 90, 20, fillColor=colors.HexColor("#e8f5e9"), strokeColor=colors.HexColor("#2e7d32")))
    d.add(String(145, y1+5, "CREPE (CNN)", fontSize=8))
    d.add(Line(217, y1+10, 232, y1+10, strokeColor=colors.black))
    d.add(Rect(234, y1, 75, 20, fillColor=colors.HexColor("#e8f5e9"), strokeColor=colors.HexColor("#2e7d32")))
    d.add(String(248, y1+5, "Notes", fontSize=8))
    d.add(Line(309, y1+10, 324, y1+10, strokeColor=colors.black))
    y2 = 168
    d.add(Rect(20, y2, 75, 18, fillColor=colors.HexColor("#f3e5f5"), strokeColor=colors.HexColor("#7b1fa2")))
    d.add(String(28, y2+4, "Chords", fontSize=7))
    d.add(Rect(100, y2, 65, 18, fillColor=colors.HexColor("#f3e5f5"), strokeColor=colors.HexColor("#7b1fa2")))
    d.add(String(112, y2+4, "Key", fontSize=7))
    d.add(Rect(170, y2, 75, 18, fillColor=colors.HexColor("#f3e5f5"), strokeColor=colors.HexColor("#7b1fa2")))
    d.add(String(182, y2+4, "Sheet", fontSize=7))
    d.add(Rect(250, y2, 75, 18, fillColor=colors.HexColor("#f3e5f5"), strokeColor=colors.HexColor("#7b1fa2")))
    d.add(String(268, y2+4, "Play guide", fontSize=7))
    d.add(Line(324, y1+10, 324, y2+9, strokeColor=colors.black))
    d.add(Line(324, y2+9, 270, y2+9, strokeColor=colors.black))
    d.add(Line(95, y2+9, 20, y2+9, strokeColor=colors.black))
    d.add(Line(165, y2+9, 100, y2+9, strokeColor=colors.black))
    d.add(Line(245, y2+9, 170, y2+9, strokeColor=colors.black))
    # Output file
    d.add(Rect(20, 128, 305, 28, fillColor=colors.HexColor("#e0f2f1"), strokeColor=colors.HexColor("#00695c")))
    d.add(String(165, 142, "Output file (PDF, DOCX, PNG, CSV, JSON, MusicXML)", fontSize=9))
    d.add(Line(47, y2, 47, 156, strokeColor=colors.black))
    d.add(Line(132, y2, 132, 156, strokeColor=colors.black))
    d.add(Line(207, y2, 207, 156, strokeColor=colors.black))
    d.add(Line(287, y2, 287, 156, strokeColor=colors.black))
    # Lyrics path (right column)
    d.add(Rect(352, 200, 158, 20, fillColor=colors.HexColor("#e8eaf6"), strokeColor=colors.HexColor("#3949ab")))
    d.add(String(395, 205, "Lyrics to Notes", fontSize=8))
    d.add(Line(431, 200, 431, 178, strokeColor=colors.black))
    d.add(Rect(352, 158, 158, 28, fillColor=colors.HexColor("#e0f2f1"), strokeColor=colors.HexColor("#00695c")))
    d.add(String(395, 170, "Keyboard + Notes & Chords per line", fontSize=8))
    d.add(Line(431, 230, 431, 220, strokeColor=colors.black))
    d.add(Line(431, 220, 431, 200, strokeColor=colors.black))
    # Labels
    d.add(String(15, 108, "Figure 1. Full project workflow: Frontend -> API -> Audio pipeline (CREPE, notes, chords, key, sheet, play guide) -> Output file; or Lyrics -> Notes & Chords.", fontSize=7))
    return d


def main():
    font_name = register_font()
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("Title", fontName=font_name, fontSize=16, alignment=1, spaceAfter=14)
    heading_style = ParagraphStyle("Heading", fontName=font_name, fontSize=13, spaceBefore=16, spaceAfter=8)
    sub_style = ParagraphStyle("Sub", fontName=font_name, fontSize=11, spaceBefore=10, spaceAfter=4)
    body_style = ParagraphStyle("Body", fontName=font_name, fontSize=10, leading=16, spaceAfter=6, leftIndent=0)

    doc = SimpleDocTemplate(OUT_PDF, pagesize=A4, leftMargin=inch, rightMargin=inch, topMargin=0.75*inch, bottomMargin=0.75*inch)
    story = []

    # Title
    story.append(Paragraph("AI Music Assistant", title_style))
    story.append(Paragraph("Full Project Documentation", ParagraphStyle("Subtitle", fontName=font_name, fontSize=12, alignment=1, spaceAfter=20)))
    story.append(Paragraph("Tech stack, libraries, models, workflow, and architecture.", body_style))
    story.append(Spacer(1, 0.2 * inch))

    # 1. Project overview
    story.append(Paragraph("1. Project Overview", heading_style))
    story.append(Paragraph("The AI Music Assistant is an end-to-end system that helps users learn to play songs on the piano. It offers two main flows:", body_style))
    story.append(Paragraph("(A) <b>Upload Song</b>: User uploads an audio file (MP3/WAV) or MIDI. The backend runs pitch detection (CREPE), note segmentation, chord and key detection, then generates a musical sheet (PNG, PDF, DOCX), play guide (text and CSV), and an accuracy report. All outputs are stored in an \"Output file\" folder.", body_style))
    story.append(Paragraph("(B) <b>Lyrics to Notes</b>: User enters song lyrics (text). The backend returns a piano keyboard image and, for each line of lyrics, the corresponding musical notes and chord progressions (e.g. for \"Twinkle, Twinkle, Little Star\").", body_style))
    story.append(Spacer(1, 0.15 * inch))

    # 2. Tech stack
    story.append(Paragraph("2. Tech Stack", heading_style))
    data = [
        ["Layer", "Technology"],
        ["Frontend", "React 18, React Router 6, Create React App"],
        ["Frontend styling", "Tailwind CSS 3, PostCSS, Autoprefixer"],
        ["Frontend HTTP", "Axios"],
        ["Backend runtime", "Python 3"],
        ["Backend API", "FastAPI, Uvicorn, python-multipart"],
        ["Pitch detection", "CREPE (CNN), TensorFlow 2 / Keras"],
        ["Audio I/O", "librosa (load MP3/WAV), audioread"],
        ["MIDI I/O", "pretty_midi"],
        ["Numerical", "NumPy, SciPy"],
        ["Notation", "music21 (MusicXML), matplotlib (staff/PNG)"],
        ["Documents", "python-docx (Word), reportlab (this PDF)"],
        ["Optional", "Demucs (stem separation for polyphony)"],
    ]
    t = Table(data, colWidths=[1.8*inch, 4.2*inch])
    row_colors = [colors.white, colors.HexColor("#f5f5f5")]
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#37474f")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, -1), font_name),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), row_colors),
    ]))
    story.append(t)
    story.append(Spacer(1, 0.15 * inch))

    # 3. Libraries (detailed)
    story.append(Paragraph("3. Libraries Used", heading_style))
    story.append(Paragraph("3.1 Backend (Python)", sub_style))
    back_libs = (
        "crepe (pitch estimation CNN), tensorflow, librosa, numpy, scipy, "
        "music21, pretty_midi, matplotlib, fastapi, uvicorn, python-multipart, python-docx. "
        "Optional: demucs (stem separation)."
    )
    story.append(Paragraph(back_libs, body_style))
    story.append(Paragraph("3.2 Frontend (JavaScript)", sub_style))
    front_libs = (
        "react, react-dom, react-router-dom, react-scripts (CRA), axios, "
        "lottie-react, web-vitals; dev: tailwindcss, postcss, autoprefixer."
    )
    story.append(Paragraph(front_libs, body_style))
    story.append(Spacer(1, 0.15 * inch))

    # 4. Models
    story.append(Paragraph("4. Models Used", heading_style))
    story.append(Paragraph("4.1 CREPE (Convolutional Recurrent Encoder for Pitch Estimation)", sub_style))
    story.append(Paragraph(
        "CREPE is a deep learning model for monophonic pitch estimation. It uses a convolutional neural network (CNN) on the raw waveform (resampled to 16 kHz) and outputs pitch in Hz and confidence at a 10 ms hop. The model is pre-trained on large datasets (e.g. MIR-1K, Bach10, RWC-Synth, MedleyDB). No autocorrelation or YIN; all pitch values come from the neural network. Model capacity used: \"full\". Viterbi smoothing is applied for stable pitch tracks.",
        body_style))
    story.append(Paragraph("4.2 Optional: Demucs (htdemucs)", sub_style))
    story.append(Paragraph(
        "When --polyphony is used, Demucs (Facebook Research) separates the mix into stems (e.g. vocals, bass). CREPE is then run on each stem to get melody and bass pitch tracks, improving accuracy on full mixes.",
        body_style))
    story.append(Paragraph("4.3 Rule-based / Heuristic Components", sub_style))
    story.append(Paragraph(
        "Note segmentation: greedy segmenter on CREPE output (min duration, pitch tolerance in cents, confidence threshold). Chord detection: template matching over 12 roots and multiple qualities (maj, min, 7, etc.) per time segment. Key detection: scores 24 keys (12 major, 12 minor) by diatonic fit of notes and chord roots. Lyrics to Notes: known-song lookup (e.g. Twinkle Twinkle) plus C-major fallback for other lyrics.",
        body_style))
    story.append(Spacer(1, 0.15 * inch))

    # 5. Workflow
    story.append(Paragraph("5. How the Workflow Works", heading_style))
    story.append(Paragraph("5.1 Audio / MIDI Pipeline", sub_style))
    story.append(Paragraph(
        "1) <b>Input</b>: User uploads MP3/WAV or MIDI via the frontend (or CLI: python main.py file.mp3). "
        "2) <b>Load/Parse</b>: For audio, librosa loads mono; for MIDI, pretty_midi returns note events and BPM. "
        "3) <b>Pitch</b>: For MP3/WAV, CREPE runs on the full mix (or on stems if --polyphony). Optionally, a low-pass filtered copy is used for bass and CREPE runs again (--multi-pitch). For MIDI, no CREPE; notes come from the file. "
        "4) <b>Notes</b>: Pitch contours are segmented into discrete notes (start, end, pitch_hz, note_name). "
        "5) <b>Chords & Key</b>: Chords are detected per time segment; key is estimated from notes and chord roots. "
        "6) <b>Outputs</b>: Play guide (CSV + learn.txt), MusicXML sheet, simple sheet (PNG/PDF with keyboard + INTRO/VERSE/CHORUS note sequences), DOCX musical sheet, and sheet accuracy JSON. All files are written to the \"Output file\" folder (or a subfolder per run when using the API).",
        body_style))
    story.append(Paragraph("5.2 Lyrics-to-Notes Flow", sub_style))
    story.append(Paragraph(
        "1) User enters lyrics in the \"Lyrics to Notes\" page. 2) Frontend sends POST /api/lyrics-to-notes with JSON { lyrics: \"...\" }. "
        "3) Backend matches known songs (e.g. Twinkle Twinkle) or uses a C-major fallback to assign notes and chords per line. "
        "4) Response includes a base64 piano keyboard image and an array of { lyric, notes, chords } per line. 5) Frontend displays the keyboard and the line-by-line notes and chords.",
        body_style))
    story.append(Spacer(1, 0.2 * inch))

    # 6. Workflow diagram
    story.append(Paragraph("6. Full Workflow Diagram", heading_style))
    pipeline_drawing = make_workflow_diagram()
    pipeline_drawing.width = 5.8 * 72
    pipeline_drawing.height = 3.0 * 72
    class DrawingFlowable(Flowable):
        def __init__(self, drawing):
            self.drawing = drawing
        def wrap(self, availWidth, availHeight):
            return (self.drawing.width, self.drawing.height)
        def draw(self):
            self.drawing.drawOn(self.canv, 0, 0)
    story.append(DrawingFlowable(pipeline_drawing))
    story.append(Spacer(1, 0.2 * inch))

    # 7. Output files
    story.append(Paragraph("7. Generated Output Files", heading_style))
    story.append(Paragraph(
        "All pipeline outputs are stored in the \"Output file\" folder. Contents: pitch_output.csv, pitch_contour.png, "
        "notes_output.csv, notes_output.json, chords_output.csv, chords_output.json, keys_output.json, "
        "sheet_accuracy.json, sheet_output.musicxml, sheet_simple.png, sheet_simple.pdf, sheet_simple.docx, "
        "play_guide.csv, play_guide_learn.txt, play_guide_by_second.csv.",
        body_style))
    story.append(Spacer(1, 0.1 * inch))

    # 8. API endpoints
    story.append(Paragraph("8. API Endpoints", heading_style))
    story.append(Paragraph("GET /api/health — Health check. POST /api/process-audio — Multipart file upload (audio or MIDI); returns notes, chords, key, play guide, sheet image/PDF/DOCX, accuracy. POST /api/lyrics-to-notes — JSON body { \"lyrics\": \"...\" }; returns lines (lyric, notes, chords) and keyboard_image_base64.", body_style))

    doc.build(story)
    print(f"PDF written to: {OUT_PDF}")
    return OUT_PDF


if __name__ == "__main__":
    main()
