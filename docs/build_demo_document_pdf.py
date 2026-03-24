"""
Build a well-structured, college-style PDF for project review/demo.

Output (overwrites):
  - AI Music Assistant — Project Demonstration Document.pdf  (project root)

Run:
  python docs/build_demo_document_pdf.py
"""

from __future__ import annotations

import os
from datetime import date

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    PageBreak,
    Table,
    TableStyle,
    Image,
    KeepTogether,
)


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(PROJECT_ROOT, "docs")
ASSETS = os.path.join(DOCS, "assets")

OUT_PDF = os.path.join(PROJECT_ROOT, "AI Music Assistant — Project Demonstration Document.pdf")


COLLEGE = "G. Pullaiah College Of Engineering And Technology"
GUIDE = "JayaBabu Sir"
TEAM = [
    ("Abhishek", "Team Leader"),
    ("Joseph", "Team Member"),
    ("Vamsi", "Team Member"),
    ("Rakesh", "Team Member"),
]


def _page_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 9)
    canvas.setFillColor(colors.HexColor("#334155"))
    canvas.drawString(0.7 * inch, 0.5 * inch, COLLEGE)
    canvas.drawRightString(A4[0] - 0.7 * inch, 0.5 * inch, f"Page {doc.page}")
    canvas.restoreState()


def img(path: str, width: float, caption: str | None = None, cap_style: ParagraphStyle | None = None):
    """Create an Image flowable + optional caption."""
    if not os.path.exists(path):
        return [Paragraph(f"<b>[Missing image]</b> {path}", cap_style)]
    im = Image(path, width=width, height=width * 0.60, kind="proportional")
    flows = [im]
    if caption and cap_style:
        flows.append(Spacer(1, 6))
        flows.append(Paragraph(caption, cap_style))
    return flows


def main():
    styles = getSampleStyleSheet()

    title = ParagraphStyle(
        "Title",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=22,
        leading=26,
        alignment=1,
        spaceAfter=14,
        textColor=colors.HexColor("#0f172a"),
    )
    subtitle = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=12,
        leading=16,
        alignment=1,
        spaceAfter=12,
        textColor=colors.HexColor("#334155"),
    )
    h1 = ParagraphStyle(
        "H1",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=16,
        leading=20,
        spaceBefore=14,
        spaceAfter=8,
        textColor=colors.HexColor("#0f172a"),
    )
    h2 = ParagraphStyle(
        "H2",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12.5,
        leading=16,
        spaceBefore=10,
        spaceAfter=6,
        textColor=colors.HexColor("#0f172a"),
    )
    body = ParagraphStyle(
        "Body",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10.5,
        leading=15.5,
        spaceAfter=6,
        textColor=colors.HexColor("#111827"),
    )
    small = ParagraphStyle(
        "Small",
        parent=body,
        fontSize=9.2,
        leading=13,
        textColor=colors.HexColor("#334155"),
    )
    figcap = ParagraphStyle(
        "FigCap",
        parent=small,
        fontName="Helvetica-Oblique",
        spaceBefore=4,
        spaceAfter=10,
    )

    doc = SimpleDocTemplate(
        OUT_PDF,
        pagesize=A4,
        leftMargin=0.7 * inch,
        rightMargin=0.7 * inch,
        topMargin=0.85 * inch,
        bottomMargin=0.85 * inch,
        title="AI Music Assistant — Project Demonstration Document",
        author=", ".join([name for name, _ in TEAM]),
    )

    story = []

    # -------------------------
    # COVER PAGE
    # -------------------------
    story.append(Spacer(1, 0.3 * inch))
    story.append(Paragraph("AI Music Assistant", title))
    story.append(Paragraph("Project Demonstration Document", subtitle))
    story.append(Spacer(1, 0.15 * inch))

    meta_data = [
        ["College", COLLEGE],
        ["Guide", GUIDE],
        ["Date", date.today().strftime("%d %b %Y")],
    ]
    meta = Table(meta_data, colWidths=[1.25 * inch, 4.75 * inch])
    meta.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 10),
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#0f172a")),
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#f1f5f9")),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#cbd5e1")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(meta)
    story.append(Spacer(1, 0.2 * inch))

    team_data = [["Team Members", "Role"]] + [[n, r] for (n, r) in TEAM]
    team_t = Table(team_data, colWidths=[3.1 * inch, 2.9 * inch])
    team_t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0ea5e9")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 10),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#cbd5e1")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(team_t)
    story.append(Spacer(1, 0.45 * inch))
    story.append(
        Paragraph(
            "<b>Submission note:</b> This document explains the full end-to-end process from song input to pitch detection "
            "(CREPE CNN), note representation, chord & key detection, and final sheet generation (keyboard + sections).",
            body,
        )
    )
    story.append(PageBreak())

    # -------------------------
    # 1. OVERVIEW
    # -------------------------
    story.append(Paragraph("1. Project Overview", h1))
    story.append(
        Paragraph(
            "AI Music Assistant is a learner-focused system that helps users understand and play a song on a piano/keyboard. "
            "The user uploads an audio file (MP3/WAV) and the system produces a clear learning sheet: a keyboard map on top and "
            "note sequences (INTRO / VERSE / CHORUS) at the bottom. Internally, the system performs pitch detection using CREPE "
            "(a deep-learning CNN model) and then applies music analysis steps: note segmentation, chord detection, and key detection.",
            body,
        )
    )
    story.append(Paragraph("<b>Main deliverable for demo:</b> Keyboard + sections learning sheet (PDF/PNG).", body))

    # Blueprint diagram
    blueprint = os.path.join(ASSETS, "docs_blueprint_architecture.png")
    story.append(Spacer(1, 6))
    story.extend(
        img(
            blueprint,
            width=5.9 * inch,
            caption="Figure 1 — Project blueprint (architecture): user → frontend → backend → audio pipeline (CREPE + post-processing) → outputs.",
            cap_style=figcap,
        )
    )

    # MVP scope
    story.append(Paragraph("2. MVP (Minimum Viable Product) and Blueprint", h1))
    story.append(
        Paragraph(
            "The MVP is the smallest complete version of the project that demonstrates the full pipeline and produces useful outputs "
            "for a reviewer. Below we list what the MVP includes, and what improvements are planned as future scope.",
            body,
        )
    )
    mvp_img = os.path.join(ASSETS, "docs_mvp_scope.png")
    story.extend(
        img(
            mvp_img,
            width=5.9 * inch,
            caption="Figure 2 — MVP scope vs future scope (what is delivered now, and what can be improved later).",
            cap_style=figcap,
        )
    )

    # -------------------------
    # 3. END-TO-END FLOW
    # -------------------------
    story.append(Paragraph("3. End-to-End Flow (non-technical view)", h1))
    story.append(
        Paragraph(
            "Think of the system as a translator: it listens to the song and translates it into piano instructions. "
            "The translation happens in stages: (1) detect pitch, (2) convert pitch to note events, (3) infer harmony (chords) and key, "
            "and (4) generate sheet outputs.",
            body,
        )
    )

    # include user pipeline image3
    pipeline_img = os.path.join(ASSETS, "image3.png")
    story.extend(
        img(
            pipeline_img,
            width=5.9 * inch,
            caption="Figure 3 — End-to-end pipeline overview (as used in our project).",
            cap_style=figcap,
        )
    )

    # -------------------------
    # 4. CREPE + CNN
    # -------------------------
    story.append(Paragraph("4. Deep Learning Component: CREPE (CNN on waveform frames)", h1))
    story.append(
        Paragraph(
            "CREPE is the core AI model we use for pitch detection. Importantly, CREPE does <b>not</b> convert the waveform into a "
            "spectrogram image first. Instead, it processes the raw audio waveform directly using a 1D CNN. "
            "For each short slice of audio, it predicts the most likely pitch (in Hz) and a confidence score.",
            body,
        )
    )
    story.append(
        Paragraph(
            "<b>What CREPE outputs:</b> a timeline of predictions: (time, pitch in Hz, confidence). "
            "The pitch plot/graph that we show in the demo is generated later from these numbers.",
            body,
        )
    )

    # CNN conv/pool diagram
    cnn_img = os.path.join(ASSETS, "docs_cnn_conv_pool_audio.png")
    story.extend(
        img(
            cnn_img,
            width=5.9 * inch,
            caption="Figure 4 — CNN processing in CREPE: waveform frame → conv filters → feature maps → pooling → dense layer → pitch bins (probabilities).",
            cap_style=figcap,
        )
    )

    # include user CREPE explanation image2
    crepe_explain = os.path.join(ASSETS, "image2.png")
    story.extend(
        img(
            crepe_explain,
            width=5.9 * inch,
            caption="Figure 5 — CREPE explanation: audio waveform is split into short slices; the CNN predicts pitch candidates and confidence; smoothing selects a stable path.",
            cap_style=figcap,
        )
    )

    story.append(Paragraph("4.1 Convolution layer (Conv1D) — in simple terms", h2))
    story.append(
        Paragraph(
            "A convolution layer uses many small 'filters' that slide over the waveform and detect patterns. "
            "For pitch, these filters learn to detect repeating wave cycles and harmonic patterns that indicate a musical note.",
            body,
        )
    )
    story.append(Paragraph("4.2 Pooling layer — why it is used", h2))
    story.append(
        Paragraph(
            "Pooling keeps the strongest evidence while reducing the amount of data. This improves stability and reduces noise sensitivity. "
            "In simple terms: it helps the model not to change its mind because of tiny waveform shifts.",
            body,
        )
    )
    story.append(Paragraph("4.3 Final CNN outcome", h2))
    story.append(
        Paragraph(
            "The CNN outputs a probability distribution over many pitch bins (covering a range like ~C1 to ~B6). "
            "The highest-probability bin becomes the predicted pitch for that moment, and the confidence indicates how strong/clear the prediction is.",
            body,
        )
    )

    # -------------------------
    # 5. AFTER CNN: NOTES / CHORDS / KEY
    # -------------------------
    story.append(PageBreak())
    story.append(Paragraph("5. Post-processing After CREPE (Notes → Chords → Key)", h1))

    story.append(Paragraph("5.1 Note representation (pitch timeline → discrete notes)", h2))
    story.append(
        Paragraph(
            "CREPE gives pitch values many times per second. Humans need discrete notes, like “A4 for 0.5 seconds”. "
            "So we segment the pitch contour into note events by filtering low-confidence frames and grouping stable pitch regions.",
            body,
        )
    )

    example_frames = [
        ["Time (s)", "Pitch (Hz)", "Confidence", "Interpretation"],
        ["12.00", "439.8", "0.91", "High confidence → likely A4"],
        ["12.01", "441.1", "0.90", "Still A4 (tiny wiggle)"],
        ["12.02", "440.4", "0.93", "Still A4"],
        ["12.03", "0", "0.12", "Low confidence → ignore"],
        ["12.04", "392.0", "0.88", "High confidence → likely G4"],
        ["12.05", "392.9", "0.86", "Still G4"],
    ]
    t = Table(example_frames, colWidths=[0.9 * inch, 1.0 * inch, 1.0 * inch, 3.1 * inch])
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#cbd5e1")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.append(KeepTogether([Paragraph("<b>Example:</b> Frame-level output from CREPE (simplified)", body), t, Spacer(1, 8)]))

    story.append(
        Paragraph(
            "<b>Output note events:</b> we convert those frames into note events like: "
            "<b>A4 (12.00 → 12.03)</b> then <b>G4 (12.04 → 12.06)</b>.",
            body,
        )
    )

    story.append(Paragraph("5.2 Chord detection (notes in a window → chord label)", h2))
    story.append(
        Paragraph(
            "Chord detection is done after notes are extracted. We look at short time windows (example: 0.5 seconds), collect "
            "which pitch classes appear (C, E, G…), and match them to chord templates (major/minor/7th).",
            body,
        )
    )
    chord_table = Table(
        [
            ["Window (s)", "Notes (pitch classes)", "Chord output"],
            ["20.0 → 20.5", "C, E, G", "C major (C)"],
            ["20.5 → 21.0", "A, C, E", "A minor (Am)"],
            ["21.0 → 21.5", "G, B, D, F", "G7"],
        ],
        colWidths=[1.3 * inch, 3.0 * inch, 1.7 * inch],
    )
    chord_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#334155")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#cbd5e1")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.append(KeepTogether([chord_table, Spacer(1, 8)]))

    story.append(Paragraph("5.3 Key detection (choose the song’s global key)", h2))
    story.append(
        Paragraph(
            "Key detection scores all 24 keys (12 major + 12 minor) and chooses the best fit based on how many notes/chords belong to the scale. "
            "Example: if the song uses chords C–F–G and notes C–D–E–F–G–A–B often, the system will strongly prefer <b>C major</b>.",
            body,
        )
    )

    # -------------------------
    # 6. OUTPUTS
    # -------------------------
    story.append(Paragraph("6. Output Generation (Sheet + Keyboard Learning Format)", h1))
    story.append(
        Paragraph(
            "After we have notes, chords, and key, we generate outputs for both musicians and beginners. "
            "For standard notation software we export MusicXML. For learning and demo, we generate a PDF/PNG sheet that shows "
            "a keyboard map on top and note sequences at the bottom.",
            body,
        )
    )

    sheet_img = os.path.join(ASSETS, "image1.png")
    story.extend(
        img(
            sheet_img,
            width=5.9 * inch,
            caption="Figure 6 — Final sheet layout used in our demo: keyboard map on top + INTRO/VERSE/CHORUS note lines below.",
            cap_style=figcap,
        )
    )

    story.append(Paragraph("7. Limitations and Future Scope", h1))
    story.append(
        Paragraph(
            "CREPE is strongest for a single dominant melody (voice/lead instrument). Full mixtures can reduce confidence. "
            "Our pipeline uses confidence filtering and optional bass extraction/stem separation to improve results. "
            "Future scope includes beat/tempo detection from audio, better polyphonic handling, and tighter UI synchronization.",
            body,
        )
    )

    story.append(Paragraph("8. Conclusion", h1))
    story.append(
        Paragraph(
            "This project demonstrates a complete AI music pipeline: upload a song, run deep-learning pitch detection with CREPE, convert pitch to notes, "
            "infer chords and key, and generate a learner-friendly musical sheet. The blueprint and MVP confirm that the system is complete and demo-ready "
            "for review.",
            body,
        )
    )

    doc.build(story, onFirstPage=_page_footer, onLaterPages=_page_footer)
    print(f"Wrote: {OUT_PDF}")


if __name__ == "__main__":
    main()

