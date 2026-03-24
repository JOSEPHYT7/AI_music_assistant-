"""
Key detection from notes and chords.

Scores all 24 keys (12 major + 12 minor) by how well observed
pitch classes and chord roots fit each key's diatonic scale.
Outputs the best key and optional alternatives.
"""

import json
from typing import List, Dict, Optional, Tuple

from chords import NOTE_NAMES, note_name_to_pitch_class

# Diatonic scale degrees (semitones from root): major and natural minor
MAJOR_SCALE = (0, 2, 4, 5, 7, 9, 11)
MINOR_SCALE = (0, 2, 3, 5, 7, 8, 10)


def get_scale_pcs(root_pc: int, scale: Tuple[int, ...]) -> set:
    """Set of pitch classes in the scale for root_pc (0-11)."""
    return {(root_pc + d) % 12 for d in scale}


# Precompute 24 keys: (key_name, set of pitch classes)
KEY_DEFINITIONS: List[Tuple[str, str, set]] = []
for root_pc in range(12):
    root_name = NOTE_NAMES[root_pc]
    KEY_DEFINITIONS.append((f"{root_name} major", "major", get_scale_pcs(root_pc, MAJOR_SCALE)))
    KEY_DEFINITIONS.append((f"{root_name} minor", "minor", get_scale_pcs(root_pc, MINOR_SCALE)))


def root_name_to_pitch_class(root: str) -> Optional[int]:
    """Chord root string (e.g. 'C', 'F#') to pitch class 0-11."""
    if not root:
        return None
    r = root.strip()
    alias = {"Db": "C#", "Eb": "D#", "Gb": "F#", "Ab": "G#", "Bb": "A#"}
    r = alias.get(r, r)
    try:
        return NOTE_NAMES.index(r)
    except ValueError:
        return None


def pitch_classes_from_notes(notes: List[dict], weight_by_duration: bool = True) -> List[Tuple[int, float]]:
    """
    Extract (pitch_class, weight) from notes. Weight is duration in sec or 1.0.
    """
    out = []
    for n in notes:
        pc = note_name_to_pitch_class(n.get("note_name", ""))
        if pc is None:
            continue
        w = float(n.get("duration_sec", 1.0)) if weight_by_duration else 1.0
        out.append((pc, w))
    return out


def pitch_classes_from_chords(chords: List[dict], weight_by_duration: bool = True) -> List[Tuple[int, float]]:
    """
    Extract (root_pitch_class, weight) from chords. Weight is chord duration or 1.0.
    """
    out = []
    for c in chords:
        pc = root_name_to_pitch_class(c.get("root", ""))
        if pc is None:
            continue
        dur = c.get("end", 0) - c.get("start", 0)
        w = max(0.01, dur) if weight_by_duration else 1.0
        out.append((pc, w))
    return out


def score_key(weighted_pcs: List[Tuple[int, float]], scale_pcs: set) -> float:
    """
    Score how well weighted pitch classes fit the key's scale.
    Diatonic notes add their weight; non-diatonic subtract.
    """
    score = 0.0
    for pc, w in weighted_pcs:
        if pc in scale_pcs:
            score += w
        else:
            score -= 0.5 * w
    return score


def detect_key(
    notes: List[dict],
    chords: List[dict],
    use_notes: bool = True,
    use_chords: bool = True,
    chord_weight: float = 1.5,
) -> dict:
    """
    Detect the most likely key from notes and chords.
    Returns dict with key_name, root, scale, confidence, and alternatives (top 3).
    """
    weighted = []
    if use_notes and notes:
        weighted.extend(pitch_classes_from_notes(notes))
    if use_chords and chords:
        for pc, w in pitch_classes_from_chords(chords):
            weighted.append((pc, w * chord_weight))
    if not weighted:
        return {
            "key_name": "C major",
            "root": "C",
            "scale": "major",
            "confidence": 0.0,
            "alternatives": [],
        }

    scores = []
    for key_name, scale, scale_pcs in KEY_DEFINITIONS:
        s = score_key(weighted, scale_pcs)
        root = key_name.split()[0]
        scores.append((key_name, root, scale, s))

    scores.sort(key=lambda x: -x[3])
    best = scores[0]
    total_weight = sum(w for _, w in weighted)
    # Normalize confidence to roughly 0-1 (best score / total_weight, capped)
    raw_best = best[3]
    confidence = min(1.0, max(0.0, (raw_best / total_weight + 0.5) / 1.2)) if total_weight > 0 else 0.0

    alternatives = [
        {"key_name": name, "root": r, "scale": sc, "score": round(s, 2)}
        for name, r, sc, s in scores[1:4]
    ]
    return {
        "key_name": best[0],
        "root": best[1],
        "scale": best[2],
        "confidence": round(confidence, 3),
        "alternatives": alternatives,
    }


def save_keys_json(path: str, result: dict):
    """Write key detection result to JSON."""
    with open(path, "w") as f:
        json.dump(result, f, indent=2)
    print(f"Saved: {path} (key: {result.get('key_name', '?')})")
