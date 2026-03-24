"""
Play guide: at each time, which piano key(s) to press.

Designed for learning — users see exactly when to press which key(s)
so they can practice and improve. Outputs CSV and a simple
"by second" and "by note" text guide.
"""

import math
from typing import List, Dict, Optional

NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def pitch_hz_to_midi(pitch_hz: float) -> Optional[int]:
    """Hz to MIDI (0-127). A4=440."""
    if pitch_hz <= 0 or not math.isfinite(pitch_hz):
        return None
    midi = 69 + 12 * math.log2(pitch_hz / 440.0)
    return max(0, min(127, round(midi)))


def piano_key_label(pitch_hz: float) -> str:
    """Standard piano key: e.g. G3, A#4 (C4 = middle C)."""
    midi = pitch_hz_to_midi(pitch_hz)
    if midi is None:
        return ""
    pc = midi % 12
    octave = (midi // 12) - 1
    return f"{NOTE_NAMES[pc]}{octave}"


def note_name_only(pitch_hz: float) -> str:
    """Note name without octave for play guide sections: e.g. G#, A, D#."""
    midi = pitch_hz_to_midi(pitch_hz)
    if midi is None:
        return ""
    return NOTE_NAMES[midi % 12]


def sec_to_mm_ss(sec: float) -> str:
    """e.g. 90.5 -> 1:30."""
    m = int(sec) // 60
    s = sec % 60
    return f"{m}:{int(s):02d}" if m > 0 else f"0:{int(s):02d}"


def hand_label(voice: Optional[str]) -> str:
    """Melody -> Right hand, Bass -> Left hand (for piano)."""
    if voice == "bass":
        return "Left hand"
    return "Right hand"


def build_play_guide_rows(notes: List[dict]) -> List[dict]:
    """One row per note: time_sec, time_display, piano_key, duration_sec, hand."""
    rows = []
    for n in notes:
        hz = n.get("pitch_hz")
        if not hz:
            continue
        key = piano_key_label(hz)
        if not key:
            continue
        start = n["start"]
        dur = n.get("duration_sec", 0.1)
        rows.append({
            "time_sec": round(start, 2),
            "time_display": sec_to_mm_ss(start),
            "piano_key": key,
            "duration_sec": round(dur, 2),
            "hand": hand_label(n.get("voice")),
        })
    rows.sort(key=lambda x: (x["time_sec"], x["hand"]))
    return rows


def notes_at_second(notes: List[dict], t_sec: int) -> List[dict]:
    """Notes that are sounding at integer second t_sec (start <= t_sec < end)."""
    out = []
    for n in notes:
        if not n.get("pitch_hz"):
            continue
        if n["start"] <= t_sec < n["end"]:
            out.append({
                "piano_key": piano_key_label(n["pitch_hz"]),
                "hand": hand_label(n.get("voice")),
                "duration_sec": n.get("duration_sec", 0),
            })
    return out


def write_play_guide_csv(rows: List[dict], path: str):
    """CSV: time_sec, time_display, piano_key, duration_sec, hand."""
    import csv
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["time_sec", "time_display", "piano_key", "duration_sec", "hand"])
        for r in rows:
            w.writerow([r["time_sec"], r["time_display"], r["piano_key"], r["duration_sec"], r["hand"]])
    print(f"Saved: {path}")


def write_play_guide_learn_txt(notes: List[dict], path: str, title: str = "How to play this song"):
    """
    Human-readable learning guide:
    - Intro and how to use
    - By second: at each second, which keys to hold
    - By note: chronological list "At 0:30 press G3 (Right hand), hold 0.5 s"
    """
    rows = build_play_guide_rows(notes)
    if not rows:
        with open(path, "w", encoding="utf-8") as f:
            f.write("No notes to show.\n")
        return
    t_max = max(n["end"] for n in notes if n.get("pitch_hz"))
    max_sec = int(t_max) + 1

    lines = [
        f"{title}",
        "=" * 60,
        "",
        "This guide tells you at each moment which piano key(s) to press.",
        "  • Right hand = melody (higher notes).  Left hand = bass (lower notes).",
        "  • Play the song and follow the time (e.g. 1:30 = 1 min 30 sec).",
        "",
        "--- BY SECOND (what to hold at each moment) ---",
        "",
    ]
    for t in range(0, max_sec):
        at = notes_at_second(notes, t)
        if not at:
            continue
        time_str = sec_to_mm_ss(float(t))
        right = [x["piano_key"] for x in at if x["hand"] == "Right hand"]
        left = [x["piano_key"] for x in at if x["hand"] == "Left hand"]
        parts = []
        if right:
            parts.append(f"Right: {', '.join(right)}")
        if left:
            parts.append(f"Left: {', '.join(left)}")
        lines.append(f"  At {time_str} (sec {t}) — {'  |  '.join(parts)}")
    lines.extend([
        "",
        "--- CHRONOLOGICAL (when to press each key) ---",
        "",
    ])
    for r in rows:
        lines.append(f"  At {r['time_display']} — Press {r['piano_key']} ({r['hand']}), hold {r['duration_sec']} s")
    lines.append("")

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Saved: {path}")


def write_play_guide_by_second_csv(notes: List[dict], path: str):
    """CSV with one row per second: second, time_display, right_hand_keys, left_hand_keys."""
    import csv
    if not notes:
        return
    t_max = max(n["end"] for n in notes if n.get("pitch_hz"))
    max_sec = int(t_max) + 1
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["second", "time_display", "right_hand_keys", "left_hand_keys"])
        for t in range(0, max_sec):
            at = notes_at_second(notes, t)
            right = [x["piano_key"] for x in at if x["hand"] == "Right hand"]
            left = [x["piano_key"] for x in at if x["hand"] == "Left hand"]
            w.writerow([t, sec_to_mm_ss(float(t)), " ".join(right), " ".join(left)])
    print(f"Saved: {path}")


def format_play_guide_sections(notes: List[dict], notes_per_line: int = 10) -> str:
    """
    Format play guide for PDF: INTRO, VERSE 1, CHORUS, VERSE 2, OUTRO with
    lines of note names only (e.g. G# A E D#), like the reference sheet.
    """
    work = sorted([n for n in notes if n.get("pitch_hz")], key=lambda x: (x["start"], x.get("voice", "")))
    if not work:
        return "No notes to show."

    t_min = min(n["start"] for n in work)
    t_max = max(n["end"] for n in work)
    duration = max(0.1, t_max - t_min)

    # Section names and approximate time ranges (proportion of song)
    sections = [
        ("INTRO", 0.0, 0.08),
        ("VERSE 1", 0.08, 0.33),
        ("CHORUS", 0.33, 0.58),
        ("VERSE 2", 0.58, 0.83),
        ("OUTRO", 0.83, 1.01),
    ]
    lines_out = []
    for label, start_frac, end_frac in sections:
        t0 = t_min + duration * start_frac
        t1 = t_min + duration * end_frac
        section_notes = [n for n in work if n["start"] < t1 and n["end"] > t0]
        if not section_notes:
            continue
        section_notes.sort(key=lambda x: (x["start"], x.get("voice", "")))
        lines_out.append(f"{label}:")
        # Group into lines of ~notes_per_line
        for i in range(0, len(section_notes), notes_per_line):
            chunk = section_notes[i : i + notes_per_line]
            note_strs = [note_name_only(n["pitch_hz"]) for n in chunk if note_name_only(n["pitch_hz"])]
            if note_strs:
                lines_out.append(" ".join(note_strs))
        lines_out.append("")

    return "\n".join(lines_out).strip() or "No notes to show."


def generate_play_guide(
    notes: List[dict],
    out_csv: str,
    out_learn_txt: str,
    out_by_second_csv: str,
    title: str = "How to play this song",
):
    """Generate all play guide files. Call from main pipeline."""
    rows = build_play_guide_rows(notes)
    if not rows:
        print("Play guide: no notes, skipping.")
        return
    write_play_guide_csv(rows, out_csv)
    write_play_guide_learn_txt(notes, out_learn_txt, title=title)
    write_play_guide_by_second_csv(notes, out_by_second_csv)
