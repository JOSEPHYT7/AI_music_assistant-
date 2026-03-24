"""
Sheet music generation from notes and key detection.

Produces MusicXML (and optionally a short accuracy report). Open MusicXML
in MuseScore, Finale, or Sibelius to export PDF. Estimated accuracy is
computed from pitch confidence, key fit, and duration quantization.
"""

import json
import math
from pathlib import Path
from typing import List, Dict, Optional, Tuple

from chords import NOTE_NAMES
from keys import get_scale_pcs, MAJOR_SCALE, MINOR_SCALE

# Default tempo for duration conversion: quarter note duration in seconds
DEFAULT_BPM = 120
SEC_PER_QUARTER_AT_120 = 60.0 / 120  # 0.5 sec per quarter


def hz_to_music21_name(pitch_hz: float) -> Optional[str]:
    """Convert Hz to music21 nameWithOctave (e.g. 'C4', 'G#3'). A4=440."""
    if pitch_hz <= 0 or not math.isfinite(pitch_hz):
        return None
    midi = 69 + 12 * math.log2(pitch_hz / 440.0)
    midi = round(midi)
    midi = max(0, min(127, midi))
    pc = midi % 12
    octave = (midi // 12) - 1
    return f"{NOTE_NAMES[pc]}{octave}"


def quantize_quarter_length(duration_sec: float, sec_per_quarter: float) -> float:
    """Quantize duration to nearest 1/16 note (0.25 quarter)."""
    q = duration_sec / sec_per_quarter
    # Nearest 0.25 (16th), min 0.25
    q = round(q * 4) / 4
    return max(0.25, min(4.0, q))


def quantize_offset_sec(sec: float, sec_per_quarter: float) -> float:
    """Snap time to 16th-note grid."""
    q = sec / sec_per_quarter
    q = round(q * 4) / 4
    return q * sec_per_quarter


def build_stream_from_notes(
    notes: List[dict],
    key_name: str,
    bpm: float = DEFAULT_BPM,
    use_voice: Optional[str] = None,
) -> "Stream":
    """
    Build a music21 Stream (single part) from note list.
    key_name e.g. 'C major', 'A minor'. use_voice None = all, 'melody' or 'bass'.
    """
    try:
        from music21 import stream, note, key as m21_key
    except ImportError:
        raise ImportError("music21 is required for sheet generation. Install: pip install music21")
    sec_per_quarter = 60.0 / bpm
    part = stream.Part()
    # Key signature
    root_scale = key_name.split()
    root = root_scale[0] if root_scale else "C"
    mode = "major" if len(root_scale) > 1 and root_scale[1].lower() == "major" else "minor"
    part.append(m21_key.Key(root, mode))
    # Sort by start time
    sorted_notes = [n for n in notes if (use_voice is None or n.get("voice") == use_voice)]
    sorted_notes.sort(key=lambda n: (n["start"], n.get("pitch_hz", 0)))
    if not sorted_notes:
        return part
    t_prev = 0.0
    for n in sorted_notes:
        pitch_name = hz_to_music21_name(n.get("pitch_hz", 0))
        if not pitch_name:
            continue
        start = quantize_offset_sec(n["start"], sec_per_quarter)
        end = quantize_offset_sec(n["end"], sec_per_quarter)
        dur_sec = max(0.01, end - start)
        qlen = quantize_quarter_length(dur_sec, sec_per_quarter)
        # Rest from t_prev to start if gap
        if start > t_prev + 0.01:
            rest_sec = start - t_prev
            rest_q = quantize_quarter_length(rest_sec, sec_per_quarter)
            part.append(note.Rest(quarterLength=rest_q))
        part.append(note.Note(pitch_name, quarterLength=qlen))
        t_prev = start + qlen * sec_per_quarter
    return part


def stream_to_musicxml(part: "Stream", out_path: str):
    """Write music21 Stream to MusicXML file."""
    from music21 import stream as m21_stream
    score = m21_stream.Score()
    score.append(part)
    score.write("musicxml", fp=out_path)


def estimate_sheet_accuracy(
    notes: List[dict],
    key_result: dict,
    chords: List[dict],
) -> dict:
    """
    Estimate how accurate the generated sheet is, based on:
    - Average CREPE confidence of notes
    - Fraction of notes that are diatonic in the detected key
    - Key detection confidence
    Returns dict with estimated_accuracy (0-1), components, and message.
    """
    if not notes:
        return {
            "estimated_accuracy": 0.0,
            "note_confidence_avg": 0.0,
            "diatonic_fraction": 0.0,
            "key_confidence": 0.0,
            "message": "No notes to evaluate.",
        }
    from chords import note_name_to_pitch_class
    root_name = key_result.get("root", "C")
    scale = key_result.get("scale", "major")
    alias = {"Db": "C#", "Eb": "D#", "Gb": "F#", "Ab": "G#", "Bb": "A#"}
    root_for_pc = alias.get(root_name, root_name)
    root_pc = NOTE_NAMES.index(root_for_pc) if root_for_pc in NOTE_NAMES else 0
    scale_pcs = get_scale_pcs(root_pc, MAJOR_SCALE if scale == "major" else MINOR_SCALE)
    confs = []
    diatonic_count = 0
    for n in notes:
        c = n.get("mean_confidence")
        if c is not None:
            confs.append(float(c))
        pc = note_name_to_pitch_class(n.get("note_name", ""))
        if pc is not None and pc in scale_pcs:
            diatonic_count += 1
    note_confidence_avg = sum(confs) / len(confs) if confs else 0.0
    diatonic_fraction = diatonic_count / len(notes) if notes else 0.0
    key_confidence = float(key_result.get("confidence", 0.0))
    # Combined: weight pitch confidence heavily, then key fit
    estimated = 0.6 * note_confidence_avg + 0.25 * diatonic_fraction + 0.15 * key_confidence
    estimated = round(min(1.0, max(0.0, estimated)), 3)
    return {
        "estimated_accuracy": estimated,
        "note_confidence_avg": round(note_confidence_avg, 4),
        "diatonic_fraction": round(diatonic_fraction, 4),
        "key_confidence": round(key_confidence, 4),
        "num_notes": len(notes),
        "message": _accuracy_message(estimated),
    }


def _accuracy_message(est: float) -> str:
    if est >= 0.95:
        return "High confidence: sheet is likely very accurate. For 99.9% see ACCURACY_GUIDE.md."
    if est >= 0.80:
        return "Good confidence: sheet is usable; review key and long notes. For higher accuracy see ACCURACY_GUIDE.md."
    if est >= 0.60:
        return "Moderate: sheet is a useful draft; expect some wrong notes or rhythms. See ACCURACY_GUIDE.md."
    return "Low: sheet is a rough sketch; use for reference only. See ACCURACY_GUIDE.md for best practices."


def generate_sheet(
    notes: List[dict],
    key_result: dict,
    output_musicxml: str,
    output_accuracy_json: str,
    chords: Optional[List[dict]] = None,
    bpm: float = DEFAULT_BPM,
    two_staves: bool = False,
):
    """
    Generate MusicXML sheet and accuracy report.
    If two_staves=True and notes have voice (melody/bass), writes two parts (treble + bass).
    Otherwise one part with all notes.
    """
    has_bass = any(n.get("voice") == "bass" for n in notes)
    if two_staves and has_bass:
        melody_part = build_stream_from_notes(notes, key_result.get("key_name", "C major"), bpm=bpm, use_voice="melody")
        bass_part = build_stream_from_notes(notes, key_result.get("key_name", "C major"), bpm=bpm, use_voice="bass")
        from music21 import stream
        score = stream.Score()
        score.append(melody_part)
        score.append(bass_part)
        score.write("musicxml", fp=output_musicxml)
    else:
        part = build_stream_from_notes(notes, key_result.get("key_name", "C major"), bpm=bpm, use_voice=None)
        stream_to_musicxml(part, output_musicxml)
    acc = estimate_sheet_accuracy(notes, key_result, chords or [])
    with open(output_accuracy_json, "w") as f:
        json.dump(acc, f, indent=2)
    print(f"Saved: {output_musicxml}")
    print(f"Saved: {output_accuracy_json} (estimated accuracy: {acc['estimated_accuracy']:.1%})")
