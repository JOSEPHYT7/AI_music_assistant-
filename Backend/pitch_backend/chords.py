"""
Chord detection for piano/keyboard from note lists.

Infers chord symbols (root + quality) per time segment by fitting
observed pitch classes to chord templates. Uses bass voice when
available for root/slash-chord hints.
"""

import csv
import json
import re
from typing import List, Dict, Set, Tuple, Optional

# Pitch classes 0-11 (C=0 .. B=11). Must match notes.NOTE_NAMES.
NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

# Chord quality: (name, set of semitone offsets from root)
# 0=root, 3=third, 4=fourth, 5=fifth, 7=seventh, etc.
CHORD_TEMPLATES: List[Tuple[str, Set[int]]] = [
    ("maj", {0, 4, 7}),
    ("min", {0, 3, 7}),
    ("dim", {0, 3, 6}),
    ("aug", {0, 4, 8}),
    ("maj7", {0, 4, 7, 11}),
    ("min7", {0, 3, 7, 10}),
    ("7", {0, 4, 7, 10}),   # dom7
    ("dim7", {0, 3, 6, 9}),
    ("sus2", {0, 2, 7}),
    ("sus4", {0, 5, 7}),
]


def note_name_to_pitch_class(note_name: str) -> Optional[int]:
    """
    Parse note_name (e.g. 'A4', 'C#-1', 'G0') to pitch class 0-11.
    Returns None if unparseable.
    """
    if not note_name or not isinstance(note_name, str):
        return None
    s = note_name.strip()
    # Strip trailing octave: digits and optional minus
    base = re.sub(r"-?\d+$", "", s)
    if not base:
        return None
    try:
        idx = NOTE_NAMES.index(base)
        return idx
    except ValueError:
        # Try Db instead of C#, etc.
        alias = {"Db": "C#", "Eb": "D#", "Gb": "F#", "Ab": "G#", "Bb": "A#"}
        base = alias.get(base, base)
        try:
            return NOTE_NAMES.index(base)
        except ValueError:
            return None


def get_notes_in_segment(
    notes: List[dict],
    seg_start: float,
    seg_end: float,
    use_voice: Optional[str] = None,
) -> List[Tuple[int, float, str]]:
    """
    Return list of (pitch_class, duration_in_segment, voice) for notes
    overlapping [seg_start, seg_end]. use_voice=None means all voices.
    """
    out = []
    for n in notes:
        if use_voice is not None and n.get("voice") != use_voice:
            continue
        start = n["start"]
        end = n["end"]
        if end <= seg_start or start >= seg_end:
            continue
        overlap_start = max(start, seg_start)
        overlap_end = min(end, seg_end)
        duration = max(0, overlap_end - overlap_start)
        pc = note_name_to_pitch_class(n.get("note_name", ""))
        if pc is None:
            continue
        out.append((pc, duration, n.get("voice") or "melody"))
    return out


def score_chord(observed_pcs: Set[int], root: int, template: Set[int]) -> float:
    """
    Score how well observed pitch classes fit chord (root + template).
    template is semitone offsets from root; we rotate to root.
    Returns: (number of observed that are in chord) - 0.5 * (observed not in chord).
    """
    chord_pcs = {(root + t) % 12 for t in template}
    fit = len(observed_pcs & chord_pcs)
    extra = len(observed_pcs - chord_pcs)
    return fit - 0.5 * extra


def detect_chord_in_segment(
    notes: List[dict],
    seg_start: float,
    seg_end: float,
    prefer_bass_root: bool = True,
) -> Optional[dict]:
    """
    Infer best-fit chord for one time segment. Returns dict with
    start, end, chord_symbol, root, quality, bass_pc (optional).
    """
    all_notes = get_notes_in_segment(notes, seg_start, seg_end, use_voice=None)
    if not all_notes:
        return None
    observed_pcs = set(pc for pc, _, _ in all_notes)

    # Optional: use lowest bass note as root hint (piano left hand)
    bass_notes = [(pc, dur) for pc, dur, v in all_notes if v == "bass"]
    bass_pc: Optional[int] = None
    if bass_notes:
        bass_pc = min(pc for pc, _ in bass_notes)

    best_score = float("-inf")
    best_root = 0
    best_quality = "maj"
    for root in range(12):
        for quality, template in CHORD_TEMPLATES:
            s = score_chord(observed_pcs, root, template)
            if prefer_bass_root and bass_pc is not None and (root == bass_pc or (root + 7) % 12 == bass_pc):
                s += 0.5
            if s > best_score:
                best_score = s
                best_root = root
                best_quality = quality

    if best_score < 0.5:
        return None
    root_name = NOTE_NAMES[best_root]
    chord_symbol = f"{root_name}{best_quality}" if best_quality != "maj" else root_name
    return {
        "start": round(seg_start, 3),
        "end": round(seg_end, 3),
        "chord_symbol": chord_symbol,
        "root": root_name,
        "quality": best_quality,
        "bass_pc": bass_pc,
        "bass_note": NOTE_NAMES[bass_pc] if bass_pc is not None else None,
    }


def detect_chords(
    notes: List[dict],
    segment_hop_sec: float = 0.25,
    segment_duration_sec: float = 0.5,
    min_notes_per_segment: int = 1,
) -> List[dict]:
    """
    Run chord detection over the full note timeline. Timeline is covered
    by overlapping segments; each segment gets one chord label.
    """
    if not notes:
        return []
    t_min = min(n["start"] for n in notes)
    t_max = max(n["end"] for n in notes)
    duration = t_max - t_min
    if duration <= 0:
        return []

    chords = []
    t = t_min
    while t < t_max:
        seg_end = min(t + segment_duration_sec, t_max)
        seg_start = t
        ch = detect_chord_in_segment(notes, seg_start, seg_end, prefer_bass_root=True)
        if ch is not None:
            chords.append(ch)
        t += segment_hop_sec
    return chords


def merge_consecutive_same_chords(chords: List[dict]) -> List[dict]:
    """Merge adjacent segments with the same chord_symbol into one."""
    if len(chords) <= 1:
        return list(chords)
    out = [dict(chords[0])]
    for c in chords[1:]:
        if out[-1]["chord_symbol"] == c["chord_symbol"] and out[-1].get("bass_note") == c.get("bass_note"):
            out[-1]["end"] = c["end"]
        else:
            out.append(dict(c))
    return out


def save_chords_csv(path: str, chords: List[dict]):
    """Save chord list to CSV."""
    if not chords:
        with open(path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["start", "end", "chord_symbol", "root", "quality", "bass_note"])
        print(f"Saved (no chords): {path}")
        return
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        headers = ["start", "end", "chord_symbol", "root", "quality", "bass_note"]
        w.writerow(headers)
        for c in chords:
            w.writerow([c.get(h) for h in headers])
    print(f"Saved: {path} ({len(chords)} chords)")


def save_chords_json(path: str, chords: List[dict]):
    """Save chord list to JSON."""
    with open(path, "w") as f:
        json.dump(chords, f, indent=2)
    print(f"Saved: {path} ({len(chords)} chords)")
