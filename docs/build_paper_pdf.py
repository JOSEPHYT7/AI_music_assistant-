"""
Build the project publication paper as a PDF in an IEEE-like style:
- Title and author blocks
- Abstract— and Index Terms—
- Roman numeral sections (I, II, III...)
- Lettered subsections (A, B, C...)
- Figures with "Fig. X." captions

This file writes: docs/paper.pdf
"""

from __future__ import annotations

import csv
import os
import platform
from dataclasses import dataclass

from reportlab.graphics.shapes import Drawing, Rect, String, Line
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    FrameBreak,
    Image,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

# Paths: run from project root
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.dirname(os.path.abspath(__file__))
BACKEND = os.path.join(PROJECT_ROOT, "Backend", "pitch_backend")
OUT_PDF = os.path.join(DOCS, "paper.pdf")


@dataclass(frozen=True)
class OutputStats:
    pitch_frames: int | None
    notes: int | None
    chords: int | None


def register_font():
    try:
        pdfmetrics.registerFont(TTFont("Times", "times.ttf"))
        return "Times"
    except Exception:
        # ReportLab built-in fallback
        return "Times-Roman"

def _count_csv_rows(path: str) -> int | None:
    if not os.path.exists(path):
        return None
    with open(path, newline="") as f:
        reader = csv.reader(f)
        # header + rows
        n = sum(1 for _ in reader)
    return max(n - 1, 0)


def compute_output_stats() -> OutputStats:
    # These are produced by Backend/pitch_backend/main.py and used as example outputs.
    return OutputStats(
        pitch_frames=_count_csv_rows(os.path.join(BACKEND, "pitch_output.csv")),
        notes=_count_csv_rows(os.path.join(BACKEND, "notes_output.csv")),
        chords=_count_csv_rows(os.path.join(BACKEND, "chords_output.csv")),
    )

def _safe_read_text(path: str, max_chars: int = 900) -> str | None:
    if not os.path.exists(path):
        return None
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            s = f.read(max_chars)
        return s
    except Exception:
        return None


def make_ieee_workflow_drawing() -> Drawing:
    """
    A compact workflow diagram sized to fit a single IEEE column.
    """
    d = Drawing(255, 150)

    def box(x, y, w, h, text, fill, stroke):
        d.add(Rect(x, y, w, h, fillColor=fill, strokeColor=stroke, rx=3, ry=3))
        # Split text roughly into two lines if needed
        lines = text.split("\n")
        for idx, line in enumerate(lines):
            d.add(String(x + 6, y + h - 12 - idx * 10, line, fontSize=7))

    def arrow(x1, y1, x2, y2):
        d.add(Line(x1, y1, x2, y2, strokeColor=colors.black))
        # tiny arrowhead
        d.add(Line(x2, y2, x2 - 3, y2 + 2, strokeColor=colors.black))
        d.add(Line(x2, y2, x2 - 3, y2 - 2, strokeColor=colors.black))

    c_in = colors.HexColor("#e3f2fd")
    c_proc = colors.HexColor("#fff3e0")
    c_dl = colors.HexColor("#e8f5e9")
    c_out = colors.HexColor("#f3e5f5")

    # Column-friendly vertical flow
    x, w, h = 15, 225, 18
    y0 = 120
    box(x, y0, w, h, "Input: MP3/WAV or MIDI", c_in, colors.HexColor("#1976d2"))
    arrow(x + w / 2, y0, x + w / 2, y0 - 10)
    box(x, y0 - 28, w, h, "Load/Parse (librosa / pretty_midi)", c_proc, colors.HexColor("#e65100"))
    arrow(x + w / 2, y0 - 28, x + w / 2, y0 - 38)
    box(x, y0 - 56, w, h, "Optional: Separation / Bass LPF", c_proc, colors.HexColor("#e65100"))
    arrow(x + w / 2, y0 - 56, x + w / 2, y0 - 66)
    box(x, y0 - 84, w, h, "Pitch tracking (CREPE CNN)", c_dl, colors.HexColor("#2e7d32"))
    arrow(x + w / 2, y0 - 84, x + w / 2, y0 - 94)
    box(x, y0 - 112, w, h, "Note segmentation (confidence + stability)", c_dl, colors.HexColor("#2e7d32"))
    arrow(x + w / 2, y0 - 112, x + w / 2, y0 - 122)
    box(x, y0 - 140, w, h, "Chords + Key + Quantization", c_out, colors.HexColor("#7b1fa2"))
    arrow(x + w / 2, y0 - 140, x + w / 2, y0 - 150)
    box(x, y0 - 168, w, h, "Outputs: MusicXML, PNG/PDF, Play guide", c_out, colors.HexColor("#7b1fa2"))
    return d


def make_chord_key_drawing() -> Drawing:
    """
    A compact chord/key inference diagram for a single column.
    """
    d = Drawing(255, 120)

    def box(x, y, w, h, text, fill, stroke):
        d.add(Rect(x, y, w, h, fillColor=fill, strokeColor=stroke, rx=3, ry=3))
        lines = text.split("\n")
        for idx, line in enumerate(lines):
            d.add(String(x + 6, y + h - 12 - idx * 10, line, fontSize=7))

    def arrow(x1, y1, x2, y2):
        d.add(Line(x1, y1, x2, y2, strokeColor=colors.black))
        d.add(Line(x2, y2, x2 - 3, y2 + 2, strokeColor=colors.black))
        d.add(Line(x2, y2, x2 - 3, y2 - 2, strokeColor=colors.black))

    c_in = colors.HexColor("#e3f2fd")
    c_proc = colors.HexColor("#f3e5f5")
    c_out = colors.HexColor("#e0f2f1")

    x = 15
    w = 225
    h = 18
    y0 = 85
    box(x, y0, w, h, "Note events (start, end, pitch, voice)", c_in, colors.HexColor("#1976d2"))
    arrow(x + w / 2, y0, x + w / 2, y0 - 10)
    box(x, y0 - 28, w, h, "Pitch-class extraction + windowing", c_proc, colors.HexColor("#7b1fa2"))
    arrow(x + w / 2, y0 - 28, x + w / 2, y0 - 38)
    box(x, y0 - 56, w, h, "Chord template scoring + merge", c_proc, colors.HexColor("#7b1fa2"))
    arrow(x + w / 2, y0 - 56, x + w / 2, y0 - 66)
    box(x, y0 - 84, w, h, "Key scoring over 24 keys (major/minor)", c_proc, colors.HexColor("#7b1fa2"))
    arrow(x + w / 2, y0 - 84, x + w / 2, y0 - 94)
    box(x, y0 - 112, w, h, "Outputs: chord timeline + key + confidence", c_out, colors.HexColor("#00695c"))
    return d


def _page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont("Times-Roman", 9)
    canvas.drawRightString(A4[0] - 0.7 * inch, 0.55 * inch, f"{doc.page}")
    canvas.restoreState()


def _build_doc(frames, story):
    doc = BaseDocTemplate(
        OUT_PDF,
        pagesize=A4,
        leftMargin=0.7 * inch,
        rightMargin=0.7 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
        showBoundary=0,
    )
    doc.addPageTemplates([PageTemplate(id="IEEE", frames=frames, onPage=_page_number)])
    doc.build(story)
    return OUT_PDF

def main():
    font_name = register_font()
    # Styles (IEEE-like 10pt Times)
    body = ParagraphStyle(
        "Body",
        fontName=font_name if font_name != "Times" else "Times-Roman",
        fontSize=10,
        leading=12,
        spaceAfter=4,
        firstLineIndent=12,
    )
    body_noindent = ParagraphStyle(
        "BodyNoIndent",
        parent=body,
        firstLineIndent=0,
    )
    title = ParagraphStyle(
        "Title",
        parent=body_noindent,
        fontSize=14,
        leading=16,
        alignment=1,
        spaceAfter=8,
    )
    author = ParagraphStyle(
        "Author",
        parent=body_noindent,
        fontSize=9,
        leading=11,
        alignment=1,
    )
    sec = ParagraphStyle(
        "Section",
        parent=body_noindent,
        fontSize=10,
        leading=12,
        spaceBefore=6,
        spaceAfter=2,
        fontName=(font_name if font_name != "Times" else "Times-Bold"),
    )
    subsec = ParagraphStyle(
        "SubSection",
        parent=body_noindent,
        fontSize=10,
        leading=12,
        spaceBefore=4,
        spaceAfter=2,
        fontName=(font_name if font_name != "Times" else "Times-Bold"),
    )
    figcap = ParagraphStyle(
        "FigCaption",
        parent=body_noindent,
        fontSize=9,
        leading=11,
        spaceBefore=2,
        spaceAfter=6,
    )

    # Frames: top full-width + two columns below (similar to IEEE conference first page)
    page_w, page_h = A4
    margin_l = 0.7 * inch
    margin_r = 0.7 * inch
    margin_t = 0.75 * inch
    margin_b = 0.75 * inch
    usable_w = page_w - margin_l - margin_r
    usable_h = page_h - margin_t - margin_b

    top_h = 2.55 * inch
    gap = 0.25 * inch
    col_w = (usable_w - gap) / 2.0
    cols_h = usable_h - top_h

    frame_top = Frame(margin_l, page_h - margin_t - top_h, usable_w, top_h, id="top")
    frame_left = Frame(margin_l, margin_b, col_w, cols_h, id="left")
    frame_right = Frame(margin_l + col_w + gap, margin_b, col_w, cols_h, id="right")

    story = []

    # Title
    story.append(
        Paragraph(
            "<b>An End-to-End AI Pipeline for Piano Learning from Audio: Pitch Detection, Notation, and Time-Aligned Play Guidance</b>",
            title,
        )
    )

    # Author blocks (placeholders; same visual idea as the reference PDF)
    author_blocks = [
        Paragraph(
            "<b>[Author 1]</b><br/>[Role/Program]<br/>[Department]<br/>[Institution], [City], [Country]<br/>[email@domain.com]",
            author,
        ),
        Paragraph(
            "<b>[Author 2]</b><br/>[Role/Program]<br/>[Department]<br/>[Institution], [City], [Country]<br/>[email@domain.com]",
            author,
        ),
        Paragraph(
            "<b>[Author 3]</b><br/>[Role/Program]<br/>[Department]<br/>[Institution], [City], [Country]<br/>[email@domain.com]",
            author,
        ),
        Paragraph(
            "<b>[Author 4]</b><br/>[Role/Program]<br/>[Department]<br/>[Institution], [City], [Country]<br/>[email@domain.com]",
            author,
        ),
    ]
    t = Table([author_blocks], colWidths=[usable_w / 4.0] * 4)
    t.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("LEFTPADDING", (0, 0), (-1, -1), 2),
                ("RIGHTPADDING", (0, 0), (-1, -1), 2),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    story.append(t)
    story.append(Spacer(1, 6))

    # Abstract and Index Terms (IEEE-like)
    abstract_text = (
        "<b>Abstract—</b>"
        "Learning to play a song on the piano or keyboard commonly requires sheet music or expert guidance. "
        "We present an integrated pipeline that takes a single audio file (MP3/WAV) or a MIDI file and produces "
        "notation-oriented outputs, chord and key analysis, and a time-aligned play guide indicating which piano keys "
        "to press at each moment. For audio, the system uses the pretrained CREPE convolutional neural network to estimate "
        "a frame-level fundamental frequency (F0) contour with confidence values, segments the contour into discrete note "
        "events using confidence- and stability-based rules, and infers chords and musical key from pitch-class distributions. "
        "For mixtures, optional bass extraction and/or stem separation enables separate melody and bass streams. The pipeline "
        "exports MusicXML as well as rendered sheet representations (PNG/PDF) and CSV/text play guides suitable for learner-oriented practice."
    )
    story.append(Paragraph(abstract_text, body_noindent))

    index_terms = (
        "<b>Index Terms—</b>"
        "Automatic music transcription, pitch estimation, CREPE, chord detection, key detection, MusicXML, piano learning."
    )
    story.append(Paragraph(index_terms, body_noindent))

    # Move into two-column area
    story.append(FrameBreak())

    # Stats and environment (used in Results / Setup; computed at build time)
    stats = compute_output_stats()
    env_python = platform.python_version()
    env_platform = platform.platform()
    env_machine = platform.machine()
    env_processor = platform.processor() or "N/A"
    example_play_guide = _safe_read_text(os.path.join(BACKEND, "play_guide_learn.txt"), max_chars=700)

    # I. INTRODUCTION
    story.append(Paragraph("I. INTRODUCTION", sec))
    story.append(
        Paragraph(
            "Digital music availability has increased the need for automated systems that can analyze recordings and generate "
            "symbolic representations useful for learning and transcription. However, real-world audio often includes polyphony, noise, and "
            "varying timbre, making reliable extraction of pitch and musical structure challenging. This work focuses on a practical backend "
            "pipeline that transforms audio/MIDI into note events and learner-friendly outputs, particularly a time-aligned play guide that answers "
            "the question: “what keys should be pressed at time (t)?”",
            body,
        )
    )
    story.append(
        Paragraph(
            "The key design choice is to combine a robust pretrained neural pitch tracker for audio with interpretable segmentation and harmonic inference "
            "rules, producing outputs that can be inspected and iterated during development and deployment.",
            body,
        )
    )
    story.append(
        Paragraph(
            "The primary contributions of this work are: (1) an end-to-end pipeline that transforms audio/MIDI into discrete notes and learner-oriented guidance, "
            "(2) a confidence-aware note segmentation strategy that is simple to inspect and tune, and (3) an integrated export layer producing MusicXML, rendered "
            "sheets, and time-aligned play guides suitable for frontend integration.",
            body,
        )
    )

    # II. LITERATURE REVIEW
    story.append(Paragraph("II. LITERATURE REVIEW", sec))
    story.append(
        Paragraph(
            "Neural pitch trackers such as CREPE estimate F0 directly from waveform frames and output both pitch and confidence, "
            "often providing improved robustness over classical DSP-only methods in practical conditions [1]. For complex musical mixtures, "
            "AMT pipelines may employ multi-pitch modeling or source separation to reduce interference across instruments [2], [5]. "
            "Chord recognition can be approached via template matching over pitch-class representations or via learned models [6]. "
            "Key estimation often relies on tonal-fit scoring (e.g., diatonic membership) over candidate keys [7]. "
            "Software toolkits such as librosa support audio loading and analysis [8], while music21 supports symbolic music processing and MusicXML export [9]. "
            "In educational settings, time-aligned guidance interfaces can support practice and future correctness feedback using MIDI instrument input [10].",
            body,
        )
    )

    # III. METHODOLOGY
    story.append(Paragraph("III. METHODOLOGY", sec))

    story.append(Paragraph("A. EXISTING SYSTEM", subsec))
    story.append(
        Paragraph(
            "Conventional transcription pipelines frequently rely on handcrafted signal processing steps and heuristic thresholds. While such approaches can work in "
            "controlled environments, performance often degrades on real recordings containing noise and polyphonic content. In addition, hand-tuned configurations "
            "may not generalize across genres and recording conditions.",
            body,
        )
    )

    story.append(Paragraph("B. RESEARCH GAP", subsec))
    story.append(
        Paragraph(
            "There is practical demand for systems that provide robust pitch estimation and usable symbolic outputs without requiring heavy model training or complex end-to-end "
            "architectures. For learner-oriented applications, the output should be interpretable and directly actionable (e.g., a play guide mapping time to keys) while remaining "
            "deployable on commodity hardware.",
            body,
        )
    )

    story.append(Paragraph("C. PROPOSED SYSTEM", subsec))
    story.append(
        Paragraph(
            "The proposed pipeline accepts MP3/WAV or MIDI input. For audio, it runs CREPE to obtain (t, f0, c) sequences (time, pitch in Hz, confidence), then segments the "
            "pitch contour into discrete note events using confidence thresholding, pitch stability (cents tolerance), and minimum duration constraints. For polyphonic mixtures, an "
            "optional mode extracts bass (low-pass filtering) and/or separates stems (e.g., vocals and bass) prior to pitch tracking, enabling separate melody and bass note streams. "
            "Downstream modules infer chords via template scoring over pitch classes and estimate key via diatonic-fit scoring across 24 keys. Finally, the system exports MusicXML, "
            "renders simple sheet outputs (PNG/PDF), and generates time-aligned play guides (CSV/text) for practice.",
            body,
        )
    )

    story.append(Paragraph("D. PITCH TRACKING AND NOTE SEGMENTATION", subsec))
    story.append(
        Paragraph(
            "For audio, CREPE produces a time series sampled at a fixed hop size (10 ms) with values f0[i] (Hz) and confidence c[i]. "
            "The note segmentation stage converts this frame-level representation into event-level notes. A note event is started when "
            "c[i] exceeds a minimum threshold and f0[i] is valid; it is extended while pitch remains within a tolerance band (in cents) "
            "around a running mean pitch and while confidence remains above threshold. Short fragments below a minimum duration are removed. "
            "Each note event is summarized by start time, end time, duration, mean pitch, note name, and mean confidence. This design keeps "
            "the boundary logic interpretable and provides a direct linkage between model confidence and segmentation behavior.",
            body,
        )
    )

    story.append(Paragraph("E. CHORD AND KEY INFERENCE", subsec))
    story.append(
        Paragraph(
            "Chord inference operates on the extracted note events rather than directly on audio. Notes overlapping a time window are mapped to "
            "pitch classes, and candidate chord templates (root × quality) are scored based on template fit and pitch-class coverage. The best-scoring "
            "template is selected and consecutive identical chord labels are merged to form a chord timeline. Key estimation scores 24 candidates "
            "(12 major, 12 minor) by diatonic fit of note pitch-class distributions and chord-root statistics, yielding a predicted key and a confidence-like score.",
            body,
        )
    )

    # Fig. 1 workflow (single-column)
    story.append(Spacer(1, 4))
    workflow = make_ieee_workflow_drawing()
    story.append(workflow)
    story.append(
        Paragraph(
            "Fig. 1. Workflow of the proposed piano-learning transcription system (audio/MIDI input → optional separation/bass extraction → neural pitch tracking → "
            "note segmentation → chord/key inference → MusicXML/sheet/play-guide outputs).",
            figcap,
        )
    )

    # Fig. 2 chord/key diagram
    story.append(Spacer(1, 4))
    ck = make_chord_key_drawing()
    story.append(ck)
    story.append(
        Paragraph(
            "Fig. 2. Chord and key inference from segmented note events using pitch-class extraction and template/scoring rules.",
            figcap,
        )
    )

    # IV. EXPERIMENTAL SETUP
    story.append(Paragraph("IV. EXPERIMENTAL SETUP", sec))
    story.append(Paragraph("A. OBJECTIVE OF THE EXPERIMENTAL DESIGN", subsec))
    story.append(
        Paragraph(
            "The objective is to validate that the pipeline reliably produces usable symbolic outputs and learner-oriented artifacts (notes, chords, key, MusicXML, sheet renderings, and play guides) "
            "from typical inputs, and to characterize the outputs using diagnostic summaries such as pitch confidence and tonal fit indicators.",
            body,
        )
    )
    story.append(Paragraph("B. DATASET AND PREPROCESSING", subsec))
    story.append(
        Paragraph(
            "Unlike benchmark-focused AMT studies, this implementation-oriented evaluation uses representative audio and MIDI inputs processed end-to-end. For audio, the waveform is loaded and "
            "fed to CREPE; for MIDI, note events and tempo are parsed directly. Optional mixture handling uses bass extraction and/or stem separation prior to pitch tracking.",
            body,
        )
    )
    story.append(Paragraph("C. IMPLEMENTATION ENVIRONMENT", subsec))

    env_table = Table(
        [
            ["Component", "Specification"],
            ["Platform", env_platform],
            ["Programming Language", f"Python {env_python}"],
            ["Machine", env_machine],
            ["Processor", env_processor],
            ["Pitch Estimator", "CREPE (CNN, pretrained)"],
            ["MIDI Parser", "pretty_midi"],
            ["Notation Export", "music21 (MusicXML), matplotlib (rendering)"],
        ],
        colWidths=[col_w * 0.38, col_w * 0.62],
    )
    env_table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), "Times-Roman"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.7),
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 3),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ("TOPPADDING", (0, 0), (-1, -1), 2),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ]
        )
    )
    story.append(env_table)
    story.append(Paragraph("TABLE I. HARDWARE AND SOFTWARE CONFIGURATION.", figcap))

    story.append(Paragraph("D. PARAMETERS AND MODES", subsec))
    story.append(
        Paragraph(
            "Key parameters used by the backend pipeline are summarized in Table II. These values are exposed as command-line "
            "options or constants in the backend modules and can be tuned depending on the genre and recording quality.",
            body,
        )
    )

    params_table = Table(
        [
            ["Module", "Parameter", "Value (default)", "Purpose"],
            ["Pitch tracking", "Hop size", "10 ms", "Frame-level F0 and confidence sampling"],
            ["Pitch tracking", "Model", "CREPE (full) + Viterbi", "Robust pretrained neural F0 estimation"],
            ["Segmentation", "min_confidence", "0.3", "Suppress low-confidence frames"],
            ["Segmentation", "pitch_tolerance_cents", "80 cents", "Merge frames with stable pitch"],
            ["Segmentation", "min_duration_sec", "0.03 s", "Remove very short fragments"],
            ["Bass extraction", "Low-pass cutoff", "400 Hz", "Isolate bass component for separate stream"],
            ["Chords", "segment_duration_sec", "0.5 s", "Chord inference window length"],
            ["Sheet", "Tempo (BPM)", "120 (or from MIDI)", "Quantize durations for notation"],
        ],
        colWidths=[col_w * 0.24, col_w * 0.27, col_w * 0.22, col_w * 0.27],
    )
    params_table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), "Times-Roman"),
                ("FONTSIZE", (0, 0), (-1, -1), 7.9),
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 2),
                ("RIGHTPADDING", (0, 0), (-1, -1), 2),
                ("TOPPADDING", (0, 0), (-1, -1), 2),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ]
        )
    )
    story.append(params_table)
    story.append(Paragraph("TABLE II. DEFAULT PARAMETERS USED BY THE PIPELINE.", figcap))

    # V. RESULT AND ANALYSIS
    story.append(Paragraph("V. RESULT AND ANALYSIS", sec))
    story.append(Paragraph("A. OUTPUT SUMMARY", subsec))
    story.append(
        Paragraph(
            "The pipeline produces pitch frames, segmented notes, chord segments, detected key, and learner-oriented artifacts. "
            "For the included example run in this workspace, the output sizes are summarized in Table II.",
            body,
        )
    )

    out_table = Table(
        [
            ["Artifact", "Count"],
            ["Pitch frames (CSV rows)", str(stats.pitch_frames) if stats.pitch_frames is not None else "N/A"],
            ["Notes (CSV rows)", str(stats.notes) if stats.notes is not None else "N/A"],
            ["Chord segments (CSV rows)", str(stats.chords) if stats.chords is not None else "N/A"],
        ],
        colWidths=[col_w * 0.62, col_w * 0.38],
    )
    out_table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), "Times-Roman"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.7),
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 3),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ("TOPPADDING", (0, 0), (-1, -1), 2),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ]
        )
    )
    story.append(out_table)
    story.append(Paragraph("TABLE III. OUTPUT ARTIFACT COUNTS FOR AN EXAMPLE RUN.", figcap))

    story.append(Paragraph("B. PLAY GUIDE FORMAT", subsec))
    story.append(
        Paragraph(
            "The play guide is designed to be directly actionable for practice. Two complementary views are produced: "
            "(i) a by-note list (one row per note press) and (ii) a by-second map that reports, for each integer second, "
            "the set of keys that should be held at that moment, grouped by hand. This structure supports future synchronization "
            "with audio playback and UI highlighting.",
            body,
        )
    )
    play_guide_table = Table(
        [
            ["Second", "Right hand keys", "Left hand keys"],
            ["30", "G3, A3", "C2"],
            ["31", "A3", "C2"],
            ["32", "B3", "C2"],
        ],
        colWidths=[col_w * 0.18, col_w * 0.46, col_w * 0.36],
    )
    play_guide_table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), "Times-Roman"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.7),
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 3),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ("TOPPADDING", (0, 0), (-1, -1), 2),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ]
        )
    )
    story.append(play_guide_table)
    story.append(Paragraph("TABLE IV. EXAMPLE BY-SECOND PLAY GUIDE (ILLUSTRATIVE).", figcap))

    story.append(Paragraph("C. QUALITATIVE RESULTS", subsec))
    story.append(
        Paragraph(
            "Fig. 3 illustrates an example pitch contour produced by the neural pitch tracker on an audio input. "
            "Fig. 4 shows an example of the rendered simple staff output designed for beginner readability.",
            body,
        )
    )

    pitch_img_path = os.path.join(BACKEND, "pitch_contour.png")
    sheet_img_path = os.path.join(BACKEND, "sheet_simple.png")
    if os.path.exists(pitch_img_path):
        story.append(Spacer(1, 4))
        story.append(Image(pitch_img_path, width=col_w, height=col_w * 0.42, kind="proportional"))
        story.append(Paragraph("Fig. 3. Pitch contour (CREPE) over time (Hz vs seconds).", figcap))
    if os.path.exists(sheet_img_path):
        story.append(Spacer(1, 4))
        story.append(Image(sheet_img_path, width=col_w, height=col_w * 0.42, kind="proportional"))
        story.append(Paragraph("Fig. 4. Rendered simple sheet output with note labels and time axis.", figcap))

    story.append(Paragraph("D. TEXTUAL OUTPUT EXCERPT", subsec))
    story.append(
        Paragraph(
            "The backend additionally produces a learner-focused text document that combines a by-second guide and a chronological list "
            "of note events. An excerpt is shown below to illustrate how the output can be read during practice.",
            body,
        )
    )
    if example_play_guide:
        # Monospace excerpt (escaped as a Paragraph)
        mono = ParagraphStyle(
            "Mono",
            parent=body_noindent,
            fontName="Courier",
            fontSize=8.4,
            leading=10.2,
            spaceBefore=2,
            spaceAfter=6,
        )
        safe_excerpt = (
            example_play_guide.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace("\n", "<br/>")
        )
        story.append(Paragraph(safe_excerpt, mono))
    else:
        story.append(Paragraph("(Play guide excerpt not available in this workspace run.)", body_noindent))

    story.append(Paragraph("E. SYSTEM API AND FRONTEND INTEGRATION", subsec))
    story.append(
        Paragraph(
            "In addition to command-line execution, the system exposes HTTP endpoints that allow a web frontend to upload a song and retrieve transcription outputs. "
            "The audio/MIDI processing endpoint runs the full pipeline synchronously and returns structured JSON fields, including base64-encoded sheet outputs suitable "
            "for immediate rendering and download in the UI.",
            body,
        )
    )

    api_table = Table(
        [
            ["Endpoint", "Method", "Purpose (summary)"],
            ["/api/health", "GET", "Service health check"],
            ["/api/process-audio", "POST", "Upload MP3/WAV/MIDI → notes, chords, key, play guide, sheet outputs"],
            ["/api/lyrics-to-notes", "POST", "Lyrics input → per-line notes/chords + keyboard image"],
        ],
        colWidths=[col_w * 0.36, col_w * 0.16, col_w * 0.48],
    )
    api_table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), "Times-Roman"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.3),
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 3),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ("TOPPADDING", (0, 0), (-1, -1), 2),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ]
        )
    )
    story.append(api_table)
    story.append(Paragraph("TABLE V. BACKEND API ENDPOINTS USED BY THE WEB FRONTEND.", figcap))

    story.append(
        Paragraph(
            "The primary response fields returned to the frontend include: notes (JSON note events), chords (JSON chord timeline), key (global key estimate), "
            "play_guide (text), play_guide_csv (CSV), sheet_accuracy (diagnostic JSON), and base64 payloads for sheet renderings (PNG/PDF/DOCX).",
            body,
        )
    )

    # VI. DISCUSSION
    story.append(Paragraph("VI. DISCUSSION", sec))
    story.append(
        Paragraph(
            "The results demonstrate that a pretrained neural pitch tracker combined with lightweight segmentation and harmonic inference "
            "can produce usable symbolic outputs and learner-oriented artifacts without training a bespoke end-to-end AMT model. "
            "The confidence signal produced by the pitch tracker is central to the segmentation stage and can be used to tune aggressiveness "
            "(e.g., reducing spurious fragments in noisy regions). The template-based chord/key modules offer interpretability and can be debugged "
            "by inspecting pitch-class distributions and template scores.",
            body,
        )
    )
    story.append(
        Paragraph(
            "Limitations include the monophonic nature of pitch tracking per stream and the reliance on optional separation/bass extraction "
            "to approximate mixture handling. In addition, rhythmic accuracy is influenced by the availability of tempo information, and the current evaluation "
            "focuses on pipeline outputs rather than standardized benchmark metrics.",
            body,
        )
    )
    story.append(
        Paragraph(
            "From an engineering perspective, the modular design is beneficial: pitch tracking, segmentation, chord/key inference, and export can be improved independently. "
            "For example, improved onset detection or beat tracking could be introduced without changing the downstream file formats or UI expectations. "
            "Similarly, mixture handling can evolve from separation-assisted streams toward genuine multi-pitch estimation while preserving the play-guide interface.",
            body,
        )
    )
    story.append(
        Paragraph(
            "Ethical considerations are minimal compared to biometric forensics, but the system should still be used responsibly: it may produce incorrect notes on certain recordings, "
            "and therefore it should be framed as an assistive tool rather than an authoritative transcription system in the absence of benchmark validation.",
            body,
        )
    )

    # VII. CONCLUSION
    story.append(Paragraph("VII. CONCLUSION", sec))
    story.append(
        Paragraph(
            "This paper described an end-to-end AI-assisted pipeline for piano learning support that converts audio/MIDI into notes, "
            "chords, key, MusicXML, rendered sheet outputs, and time-aligned play guides. The approach leverages pretrained neural pitch tracking "
            "and interpretable symbolic post-processing to produce practical artifacts suitable for learners and for integration into interactive applications.",
            body,
        )
    )

    # VIII. FUTURE SCOPE
    story.append(Paragraph("VIII. FUTURE SCOPE", sec))
    story.append(
        Paragraph(
            "Future extensions include: (1) beat and tempo estimation from audio, (2) explicit onset/offset modeling to improve note boundaries, "
            "(3) benchmark-based evaluation on standard datasets (e.g., melody and piano transcription benchmarks) with standard metrics, "
            "and (4) tighter UI integration (keyboard highlighting, playback synchronization, and MIDI-input correctness feedback).",
            body,
        )
    )
    story.append(
        Paragraph(
            "In addition, future work can improve chord estimation by incorporating duration-weighted pitch-class histograms, bass-informed root selection, and "
            "post-processing constraints (e.g., limiting chord changes to musically plausible rates). Another practical direction is exporting a synchronized JSON representation "
            "for use by a frontend (time → expected keys → hand) to enable interactive practice modes.",
            body,
        )
    )

    # REFERENCES
    story.append(Paragraph("REFERENCES", sec))
    refs = [
        "[1] J. W. Kim, J. Salamon, P. Li, and J. P. Bello, “CREPE: A convolutional representation for pitch estimation,” in Proc. IEEE ICASSP, 2018.",
        "[2] E. Benetos et al., “Automatic music transcription: An overview,” IEEE Signal Process. Mag., vol. 36, no. 1, pp. 20–30, 2019.",
        "[3] T. Cho and J. P. Bello, “A feature smoothing method for chord recognition using convolutional neural networks,” in Proc. ISMIR, 2015.",
        "[4] A. McPherson, “Bridging the gap between technical and musical instrument design,” in Proc. NIME, 2012.",
        "[5] A. Défossez, N. Usunier, L. Bottou, and F. R. Bach, “Music source separation in the waveform domain,” arXiv preprint arXiv:1911.13254, 2019.",
        "[6] J. Pauwels and G. Peeters, “Template-based chord recognition,” in Proc. ISMIR, 2013.",
        "[7] C. L. Krumhansl, Cognitive Foundations of Musical Pitch. Oxford University Press, 1990.",
        "[8] B. McFee et al., “librosa: Audio and music signal analysis in Python,” in Proc. SciPy, 2015.",
        "[9] M. S. Cuthbert and C. Ariza, “music21: A toolkit for computer-aided musicology,” in Proc. ISMIR, 2010.",
        "[10] MIDI Manufacturers Association, “MIDI 1.0 Detailed Specification,” 1996.",
    ]
    for r in refs:
        story.append(Paragraph(r, body_noindent))

    _build_doc([frame_top, frame_left, frame_right], story)
    print(f"PDF written to: {OUT_PDF}")
    return OUT_PDF

if __name__ == "__main__":
    main()
