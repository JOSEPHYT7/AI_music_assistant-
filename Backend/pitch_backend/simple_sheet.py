"""
Simple, beginner-friendly sheet music as PNG and PDF (no MuseScore needed).

Draws a readable staff with note names (C, D, E...) and note lengths.
Uses only matplotlib — runs in the same pipeline, free and open source.
"""

import math
from pathlib import Path
from typing import List, Dict, Optional, Tuple

# Note name without octave for display (beginner-friendly)
NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def pitch_hz_to_midi(pitch_hz: float) -> Optional[int]:
    """Convert Hz to MIDI note number (0-127). A4=440."""
    if pitch_hz <= 0 or not math.isfinite(pitch_hz):
        return None
    midi = 69 + 12 * math.log2(pitch_hz / 440.0)
    return max(0, min(127, round(midi)))


def note_name_to_display(note_name: str) -> str:
    """From 'G-1' or 'A#4' get display string 'G' or 'A#' (for beginners)."""
    if not note_name:
        return ""
    base = note_name.rstrip("0123456789-")
    return base if base else note_name


def get_note_y_position(midi: int, staff_center_midi: int = 64) -> float:
    """Staff vertical position: 0.5 units per semitone. Treble center ~64 (E4)."""
    return (midi - staff_center_midi) * 0.5


def get_duration_quarters(duration_sec: float, sec_per_quarter: float) -> float:
    """Duration in quarter-note units (for visual length)."""
    if sec_per_quarter <= 0:
        return 0.25
    return max(0.25, min(4.0, duration_sec / sec_per_quarter))


def render_simple_sheet(
    notes: List[dict],
    key_result: Dict,
    out_png: str,
    out_pdf: str,
    bpm: float = 120,
    max_duration_sec: float = 60,
    two_staves: bool = False,
    title: str = "Sheet music (beginner-friendly)",
):
    """
    Draw a simple staff with notes and note names. Saves PNG and PDF.
    Beginners: each note shows its letter name (C, D, E, G, A#, etc.).
    """
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import matplotlib.patches as mpatches
    except ImportError:
        raise ImportError("matplotlib is required. Install: pip install matplotlib")

    sec_per_quarter = 60.0 / bpm
    key_name = key_result.get("key_name", "C major")

    # Filter notes within time window for readability (first page)
    work = [n for n in notes if n["start"] < max_duration_sec and n.get("pitch_hz")]
    if not work:
        work = [n for n in notes if n.get("pitch_hz")][:60]
    if not work:
        plt.figure(figsize=(12, 4))
        plt.text(0.5, 0.5, "No notes in range.", ha="center", va="center", fontsize=14)
        plt.savefig(out_png, dpi=150, bbox_inches="tight")
        plt.savefig(out_pdf, format="pdf", bbox_inches="tight")
        plt.close()
        print(f"Saved (no notes): {out_png}, {out_pdf}")
        return

    # Split melody / bass if two staves
    melody_notes = [n for n in work if n.get("voice") != "bass"]
    bass_notes = [n for n in work if n.get("voice") == "bass"]
    if not melody_notes:
        melody_notes = work
        bass_notes = []
    if two_staves and bass_notes:
        staves = [("Melody (right hand)", melody_notes, 64), ("Bass (left hand)", bass_notes, 40)]
    else:
        staves = [("Melody", melody_notes, 64)]

    fig_h = 4.0 * len(staves) + 1.5
    fig, axes = plt.subplots(len(staves), 1, figsize=(14, fig_h), sharex=True)
    if len(staves) == 1:
        axes = [axes]
    fig.suptitle(title, fontsize=16, fontweight="bold")
    t_min = min(n["start"] for n in work)
    t_max = min(max(n["end"] for n in work), max_duration_sec)
    time_span = max(1, t_max - t_min)

    for ax, (staff_label, part_notes, center_midi) in zip(axes, staves):
        ax.set_ylabel(staff_label, fontsize=12)
        ax.set_xlim(t_min - 0.5, t_max + 0.5)
        # Staff: 5 lines around center
        staff_y0 = get_note_y_position(center_midi - 4, center_midi)
        staff_y1 = get_note_y_position(center_midi + 4, center_midi)
        for i in range(5):
            y = staff_y0 + (staff_y1 - staff_y0) * i / 4
            ax.axhline(y, color="black", linewidth=0.8, xmin=0, xmax=1)
        ax.set_ylim(staff_y0 - 3, staff_y1 + 3)
        ax.set_yticks([])
        ax.grid(False)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_visible(False)

        for n in part_notes:
            midi = pitch_hz_to_midi(n.get("pitch_hz", 0))
            if midi is None:
                continue
            start = n["start"]
            dur_sec = n.get("duration_sec", 0.1)
            y = get_note_y_position(midi, center_midi)
            q = get_duration_quarters(dur_sec, sec_per_quarter)
            # Note head (circle)
            circle = plt.Circle((start, y), 0.12, color="black", fill=True, zorder=2)
            ax.add_patch(circle)
            # Stem / duration bar (horizontal line to the right)
            w = min(1.5, 0.3 * q)
            ax.plot([start, start + w], [y, y], "k-", linewidth=2, zorder=1)
            # Note name for beginners (above the note)
            label = note_name_to_display(n.get("note_name", ""))
            if label:
                ax.text(start, y + 0.5, label, ha="center", va="bottom", fontsize=9, fontweight="bold")

    axes[-1].set_xlabel("Time (seconds)", fontsize=11)
    axes[0].text(0.02, 0.98, f"Key: {key_name}  |  Tempo: {bpm:.0f} BPM", transform=axes[0].transAxes, fontsize=10, va="top")
    fig.tight_layout()
    fig.savefig(out_png, dpi=150, bbox_inches="tight")
    fig.savefig(out_pdf, format="pdf", bbox_inches="tight")
    plt.close(fig)
    print(f"Saved simple sheet: {out_png}, {out_pdf}  (See HOW_TO_READ_SHEET.md for beginners.)")


def render_simple_sheet_single_page(
    notes: List[dict],
    key_result: Dict,
    out_png: str,
    out_pdf: str,
    bpm: float = 120,
    max_notes: int = 80,
    title: str = "Sheet music (beginner-friendly)",
):
    """
    One staff, first max_notes notes, with note names. Fits one page.
    """
    sec_per_quarter = 60.0 / bpm
    notes = sorted([n for n in notes if n.get("pitch_hz")], key=lambda x: (x["start"], x.get("voice", "")))[:max_notes]
    if not notes:
        return
    key_name = key_result.get("key_name", "C major")
    melody = [n for n in notes if n.get("voice") != "bass"]
    if not melody:
        melody = notes
    t_min = min(n["start"] for n in melody)
    t_max = max(n["end"] for n in melody)

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return

    fig, ax = plt.subplots(figsize=(14, 5))
    ax.set_title(title, fontsize=14, fontweight="bold")
    center_midi = 64
    staff_y0 = get_note_y_position(center_midi - 4, center_midi)
    staff_y1 = get_note_y_position(center_midi + 4, center_midi)
    for i in range(5):
        y = staff_y0 + (staff_y1 - staff_y0) * i / 4
        ax.axhline(y, color="black", linewidth=1, xmin=0, xmax=1)
    ax.set_ylim(staff_y0 - 2.5, staff_y1 + 2.5)
    ax.set_xlim(t_min - 0.2, t_max + 0.5)
    ax.set_yticks([])
    ax.set_xlabel("Time (seconds)")
    ax.text(0.02, 0.98, f"Key: {key_name}  |  Each note shows its letter name (C, D, E, G, A#...)", transform=ax.transAxes, fontsize=10, va="top")

    for n in melody:
        midi = pitch_hz_to_midi(n.get("pitch_hz", 0))
        if midi is None:
            continue
        start = n["start"]
        y = get_note_y_position(midi, center_midi)
        circle = plt.Circle((start, y), 0.08, color="black", fill=True, zorder=2)
        ax.add_patch(circle)
        dur_sec = n.get("duration_sec", 0.1)
        q = get_duration_quarters(dur_sec, sec_per_quarter)
        w = min(0.8, 0.2 * q)
        ax.plot([start, start + w], [y, y], "k-", linewidth=1.5, zorder=1)
        label = note_name_to_display(n.get("note_name", ""))
        if label:
            ax.text(start, y + 0.4, label, ha="center", va="bottom", fontsize=8, fontweight="bold")

    fig.tight_layout()
    fig.savefig(out_png, dpi=150, bbox_inches="tight")
    fig.savefig(out_pdf, format="pdf", bbox_inches="tight")
    plt.close(fig)
    print(f"Saved simple sheet: {out_png}, {out_pdf}  (See HOW_TO_READ_SHEET.md for beginners.)")
