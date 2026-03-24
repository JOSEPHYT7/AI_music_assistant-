"""
Note representation from pitch (Hz): convert to note names and segment
continuous pitch contour into discrete notes. Supports multiple voices
(melody + bass) when multi-pitch detection is used.
"""

import csv
import json
from dataclasses import dataclass, asdict
from typing import List, Optional, Tuple

import numpy as np

# 12-TET: A4 = 440 Hz. C0 = 440 * 2^(-4.75) ≈ 16.35 Hz
A4_HZ = 440.0
NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def hz_to_note(hz: float) -> Tuple[str, int]:
    """
    Convert frequency (Hz) to note name and octave (12-TET, A4=440).
    Returns (note_name, octave), e.g. ("A", 4), ("C#", 3).
    """
    if hz <= 0 or not np.isfinite(hz):
        return ("", -1)
    # semitones above C0: n = 12 * log2(f / C0), C0 = 440 * 2^(-4.75)
    n = 12 * np.log2(hz / (A4_HZ * 2 ** (-9 / 12)))  # C0 = A4 * 2^(-9/12)
    semitone = int(round(n)) % 12
    octave = int(np.floor(n / 12))
    return (NOTE_NAMES[semitone], octave)


def hz_to_note_str(hz: float) -> str:
    """Format as 'A4', 'C#3', etc. Unvoiced returns ''."""
    name, octave = hz_to_note(hz)
    if not name:
        return ""
    return f"{name}{octave}"


def segment_into_notes(
    time: np.ndarray,
    pitch_hz: np.ndarray,
    confidence: np.ndarray,
    min_duration_sec: float = 0.03,
    pitch_tolerance_cents: float = 80,
    min_confidence: float = 0.3,
) -> List[dict]:
    """
    Segment pitch contour into discrete notes. Consecutive frames with
    similar pitch (within tolerance) and above min_confidence form one note.
    Returns list of dicts: start, end, duration_sec, pitch_hz, note_name, mean_confidence.
    """
    if len(time) == 0:
        return []
    # 100 cents = 1 semitone; ratio for `cents` is 2^(cents/1200)
    ratio = 2 ** (pitch_tolerance_cents / 1200.0)
    hop = time[1] - time[0] if len(time) > 1 else 0.01

    notes = []
    i = 0
    while i < len(time):
        if pitch_hz[i] <= 0 or confidence[i] < min_confidence or not np.isfinite(pitch_hz[i]):
            i += 1
            continue
        start = time[i]
        p0 = pitch_hz[i]
        # grow segment while pitch is within tolerance and confident
        j = i + 1
        while j < len(time):
            if confidence[j] < min_confidence or not np.isfinite(pitch_hz[j]) or pitch_hz[j] <= 0:
                break
            if pitch_hz[j] < p0 / ratio or pitch_hz[j] > p0 * ratio:
                break
            j += 1
        end = time[j - 1] + hop
        duration = end - start
        if duration >= min_duration_sec:
            mean_pitch = float(np.mean(pitch_hz[i:j]))
            mean_conf = float(np.mean(confidence[i:j]))
            note_name = hz_to_note_str(mean_pitch)
            if note_name:
                notes.append({
                    "start": round(start, 4),
                    "end": round(end, 4),
                    "duration_sec": round(duration, 4),
                    "pitch_hz": round(mean_pitch, 2),
                    "note_name": note_name,
                    "mean_confidence": round(mean_conf, 4),
                })
        i = j
    return notes


def save_notes_csv(path: str, notes: List[dict], voice: Optional[str] = None):
    """Save notes to CSV. If voice is set, add a 'voice' column."""
    if not notes:
        with open(path, "w", newline="") as f:
            w = csv.writer(f)
            headers = ["start", "end", "duration_sec", "pitch_hz", "note_name", "mean_confidence"]
            if voice is not None:
                headers.append("voice")
            w.writerow(headers)
        print(f"Saved (no notes): {path}")
        return
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        headers = list(notes[0].keys())
        if voice is not None and "voice" not in headers:
            headers = headers + ["voice"]
        w.writerow(headers)
        for n in notes:
            row = [n.get(k) for k in headers if k in n]
            if voice is not None and "voice" not in n:
                row.append(voice)
            w.writerow(row)
    print(f"Saved: {path} ({len(notes)} notes)")


def save_notes_json(path: str, notes: List[dict], voice: Optional[str] = None):
    """Save notes to JSON. If voice is set, add 'voice' to each note."""
    out = list(notes)
    if voice is not None:
        for n in out:
            n["voice"] = voice
    with open(path, "w") as f:
        json.dump(out, f, indent=2)
    print(f"Saved: {path} ({len(out)} notes)")
