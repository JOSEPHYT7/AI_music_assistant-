"""
MIDI input support for high-accuracy note and sheet generation.

When the input is a .mid/.midi file, notes come directly from the MIDI
source (no pitch guessing), giving maximum accuracy for chords, key, and sheet.
"""

import math
from pathlib import Path
from typing import List, Dict, Optional, Tuple

# MIDI pitch to Hz: A4 = 69 = 440 Hz
A4_MIDI = 69
A4_HZ = 440.0
NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def midi_pitch_to_hz(midi_pitch: int) -> float:
    """Convert MIDI note number (0-127) to frequency in Hz."""
    return A4_HZ * (2.0 ** ((midi_pitch - A4_MIDI) / 12.0))


def midi_pitch_to_note_name(midi_pitch: int) -> str:
    """Convert MIDI note number to note name with octave (e.g. C4, G#3)."""
    pc = midi_pitch % 12
    octave = (midi_pitch // 12) - 1
    return f"{NOTE_NAMES[pc]}{octave}"


def load_midi(midi_path: str) -> Tuple[List[dict], Optional[float], Optional[str]]:
    """
    Load a MIDI file and return notes in our pipeline format.
    Returns: (notes, estimated_bpm, key_from_metadata_or_none).
    Each note: start, end, duration_sec, pitch_hz, note_name, mean_confidence=1.0, voice=...
    """
    try:
        import pretty_midi
    except ImportError:
        raise ImportError("pretty_midi is required for MIDI input. Install: pip install pretty_midi")
    path = Path(midi_path)
    if not path.exists():
        raise FileNotFoundError(f"MIDI file not found: {midi_path}")
    pm = pretty_midi.PrettyMIDI(str(path))
    notes = []
    # Estimate tempo (use first tempo change or default 120)
    bpm = 120.0
    if pm.get_tempo_changes():
        tempos, times = pm.get_tempo_changes()
        if len(tempos) > 0:
            bpm = pm.get_tempo_changes()[0][0]  # first tempo
    # Map instrument index to voice name for multi-track
    voice_map = ["melody", "bass", "mid", "other"]
    for inst_idx, inst in enumerate(pm.instruments):
        voice = voice_map[inst_idx] if inst_idx < len(voice_map) else f"track_{inst_idx}"
        # Prefer instrument name if present
        if inst.name and inst.name.strip():
            name_lower = inst.name.strip().lower()
            if "bass" in name_lower or "left" in name_lower:
                voice = "bass"
            elif "melody" in name_lower or "vocal" in name_lower or "right" in name_lower or "piano" in name_lower:
                voice = "melody"
        for n in inst.notes:
            start = float(n.start)
            end = float(n.end)
            duration_sec = end - start
            pitch_hz = midi_pitch_to_hz(n.pitch)
            note_name = midi_pitch_to_note_name(n.pitch)
            notes.append({
                "start": round(start, 4),
                "end": round(end, 4),
                "duration_sec": round(duration_sec, 4),
                "pitch_hz": round(pitch_hz, 2),
                "note_name": note_name,
                "mean_confidence": 1.0,  # MIDI = no pitch uncertainty
                "voice": voice,
            })
    notes.sort(key=lambda x: (x["start"], x.get("voice", "")))
    # Key from MIDI metadata if available (pretty_midi doesn't always have it)
    key_meta = None
    return notes, bpm, key_meta
