"""
Musical sheet PDF: piano keyboard diagram at top + how-to-play guide below.

Format inspired by piano-keyboard-guide.com: clear keyboard layout (C–B)
then a practical play guide so learners know which keys to press.
Output: single PDF with keyboard image and play guide text (learn.txt style).
"""

from pathlib import Path
from typing import Optional

# White keys per octave (natural notes)
WHITE_KEYS = ["C", "D", "E", "F", "G", "A", "B"]
# Black key positions: after C, D, F, G, A (indices 0,1,3,4,5 in the 7-white pattern)
BLACK_KEY_OFFSETS = (0, 1, 3, 4, 5)  # C#, D#, F#, G#, A#
# Number of octaves to show (2–3 for readability; 2.5 matches reference image)
DEFAULT_OCTAVES = 3


def _draw_piano_keyboard_axes(ax, num_octaves: int = DEFAULT_OCTAVES):
    """
    Draw a horizontal piano keyboard: white keys labeled C–B, black keys above.
    Matches the reference: ~2.5 octaves with both white and black keys.
    """
    import matplotlib.patches as mpatches
    num_whites = len(WHITE_KEYS) * num_octaves
    key_width = 1.0
    total_width = num_whites * key_width
    white_height = 1.2
    black_height = 0.72
    black_width = 0.6
    black_y = white_height - black_height

    ax.set_xlim(-0.5, total_width + 0.5)
    ax.set_ylim(-0.25, white_height + 0.1)
    ax.set_aspect("equal")
    ax.axis("off")

    # White keys
    for i in range(num_whites):
        note = WHITE_KEYS[i % 7]
        x = i * key_width
        rect = mpatches.Rectangle(
            (x, 0), key_width, white_height,
            facecolor="#fafafa", edgecolor="#333", linewidth=1.2
        )
        ax.add_patch(rect)
        ax.text(x + key_width / 2, -0.08, note, ha="center", va="top", fontsize=10, fontweight="bold")

    # Black keys (groups of 2 and 3)
    for octave in range(num_octaves):
        for ki, offset in enumerate(BLACK_KEY_OFFSETS):
            i = octave * 7 + offset
            x_center = i * key_width + key_width - black_width / 2
            rect = mpatches.Rectangle(
                (x_center, black_y), black_width, black_height,
                facecolor="#1a1a1a", edgecolor="#333", linewidth=0.8
            )
            ax.add_patch(rect)

    ax.set_title("Piano keyboard — use the note names below to find each key", fontsize=11)


def get_keyboard_image_bytes(num_octaves: int = DEFAULT_OCTAVES) -> bytes:
    """Draw the piano keyboard to a PNG and return the image bytes (for DOCX embedding)."""
    import io
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(10, 2))
    _draw_piano_keyboard_axes(ax, num_octaves=num_octaves)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=120, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf.read()


def _wrap_text(text: str, width_chars: int = 90) -> list:
    """Wrap long lines for display."""
    lines = []
    for raw in text.replace("\r", "").split("\n"):
        while len(raw) > width_chars:
            lines.append(raw[:width_chars].rstrip())
            raw = raw[width_chars:].lstrip()
        lines.append(raw)
    return lines


def render_musical_sheet_pdf(
    play_guide_text: str,
    out_pdf: str,
    title: str = "How to play — Piano",
    num_octaves: int = DEFAULT_OCTAVES,
) -> None:
    """
    Create a PDF with:
      1. At the top: piano keyboard diagram (white keys labeled C, D, E, F, G, A, B).
      2. Below: the play guide text (same content as play_guide_learn.txt).

    This matches the format expected by learners (keyboard layout + play guide).
    """
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import matplotlib.patches as mpatches
    except ImportError:
        raise ImportError("matplotlib is required. Install: pip install matplotlib")

    try:
        from matplotlib.backends.backend_pdf import PdfPages
    except ImportError:
        PdfPages = None

    if not play_guide_text.strip():
        play_guide_text = "No play guide available for this song."

    # Split content into chunks that fit on one page (approx line limit per page)
    lines = _wrap_text(play_guide_text, width_chars=95)
    lines_per_page = 42
    chunks = []
    for i in range(0, len(lines), lines_per_page):
        chunks.append("\n".join(lines[i : i + lines_per_page]))
    if not chunks:
        chunks = [play_guide_text or "No play guide available for this song."]

    with PdfPages(out_pdf) as pdf:
        for page_idx, chunk in enumerate(chunks):
            fig = plt.figure(figsize=(11, 8.5))
            if page_idx == 0:
                # First page: keyboard at top, then play guide
                ax_keyboard = fig.add_axes([0.05, 0.58, 0.9, 0.35])
                _draw_piano_keyboard_axes(ax_keyboard, num_octaves=num_octaves)
                ax_text = fig.add_axes([0.08, 0.04, 0.84, 0.50])
                ax_text.axis("off")
                ax_text.text(0.5, 1.0, title, transform=ax_text.transAxes,
                            fontsize=14, fontweight="bold", ha="center", va="top")
                ax_text.text(0.5, 0.94, "Follow INTRO, VERSE 1, CHORUS, etc. — each line lists the notes to play in order.",
                            transform=ax_text.transAxes, fontsize=10, ha="center", va="top")
                ax_text.text(0, 0.88, chunk, transform=ax_text.transAxes, fontsize=8,
                             verticalalignment="top", horizontalalignment="left",
                             fontfamily="monospace")
            else:
                # Later pages: play guide only
                ax_text = fig.add_axes([0.08, 0.06, 0.84, 0.88])
                ax_text.axis("off")
                ax_text.text(0, 1.0, chunk, transform=ax_text.transAxes, fontsize=8,
                             verticalalignment="top", horizontalalignment="left",
                             fontfamily="monospace")

            pdf.savefig(fig, bbox_inches="tight")
            plt.close(fig)

    print(f"Saved musical sheet PDF (keyboard + play guide): {out_pdf}")


def render_musical_sheet_pdf_from_file(
    play_guide_learn_path: str,
    out_pdf: str,
    title: str = "How to play — Piano",
) -> None:
    """Load play guide from learn.txt and render the musical sheet PDF."""
    path = Path(play_guide_learn_path)
    if not path.exists():
        raise FileNotFoundError(f"Play guide not found: {play_guide_learn_path}")
    text = path.read_text(encoding="utf-8")
    render_musical_sheet_pdf(text, out_pdf, title=title)


def render_musical_sheet_pdf_with_sections(
    notes: list,
    out_pdf: str,
    title: str = "How to play — Piano",
    notes_per_line: int = 10,
) -> None:
    """
    Render the musical sheet PDF in the desired format: piano keyboard at top,
    then INTRO / VERSE 1 / CHORUS / VERSE 2 / OUTRO with lines of note
    sequences (e.g. G# A E D#).
    """
    from play_guide import format_play_guide_sections
    sectioned_text = format_play_guide_sections(notes, notes_per_line=notes_per_line)
    render_musical_sheet_pdf(sectioned_text, out_pdf, title=title)


def render_musical_sheet_png(
    notes: list,
    out_png: str,
    title: str = "How to play — Piano",
    notes_per_line: int = 10,
    num_octaves: int = DEFAULT_OCTAVES,
) -> None:
    """
    Render the musical sheet as a single PNG in the reference format:
    piano keyboard at top, then INTRO:, VERSE 1:, CHORUS:, etc. with note lines.
    """
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        raise ImportError("matplotlib is required. Install: pip install matplotlib")

    from play_guide import format_play_guide_sections
    sectioned_text = format_play_guide_sections(notes, notes_per_line=notes_per_line)
    lines = [ln for ln in sectioned_text.split("\n") if ln.strip()]

    fig = plt.figure(figsize=(11, 10))
    # Keyboard at top
    ax_kb = fig.add_axes([0.05, 0.72, 0.9, 0.22])
    _draw_piano_keyboard_axes(ax_kb, num_octaves=num_octaves)
    # Text area: section headers bold, note lines normal
    ax_txt = fig.add_axes([0.08, 0.04, 0.84, 0.64])
    ax_txt.axis("off")
    ax_txt.set_xlim(0, 1)
    ax_txt.set_ylim(0, 1)
    section_headers = ("INTRO", "VERSE 1", "VERSE 2", "CHORUS", "OUTRO")
    line_height = 0.038
    y = 1.0
    for line in lines:
        if not line:
            continue
        is_header = line.endswith(":") and line[:-1].strip() in section_headers
        if is_header:
            ax_txt.text(0.5, y, line, transform=ax_txt.transAxes, fontsize=12, fontweight="bold",
                        ha="center", va="top", fontfamily="sans-serif")
        else:
            ax_txt.text(0, y, line, transform=ax_txt.transAxes, fontsize=10,
                        ha="left", va="top", fontfamily="monospace")
        y -= line_height
        if y < 0:
            break
    fig.savefig(out_png, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved musical sheet PNG (keyboard + sections): {out_png}")
