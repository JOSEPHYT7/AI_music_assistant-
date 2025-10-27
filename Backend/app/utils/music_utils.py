"""
Music theory and notation utilities
"""
import re
from typing import List, Tuple, Optional
from music21 import stream, note, chord, meter, tempo, key, pitch
import pretty_midi


def parse_notes_string(notes_str: str) -> List[str]:
    """
    Parse notes string into individual notes
    """
    # Split by spaces and clean up
    notes = [note.strip() for note in notes_str.split() if note.strip()]
    return notes


def generate_chord_progression(key: str, progression_type: str = "basic") -> List[str]:
    """
    Generate chord progression based on key and type
    """
    # Basic chord progressions for each key
    progressions = {
        "basic": {
            "C": ["C", "Am", "F", "G"],
            "G": ["G", "Em", "C", "D"],
            "D": ["D", "Bm", "G", "A"],
            "A": ["A", "F#m", "D", "E"],
            "E": ["E", "C#m", "A", "B"],
            "F": ["F", "Dm", "Bb", "C"],
            "Bb": ["Bb", "Gm", "Eb", "F"],
            "Eb": ["Eb", "Cm", "Ab", "Bb"]
        },
        "jazz": {
            "C": ["Cmaj7", "Am7", "Fmaj7", "G7"],
            "G": ["Gmaj7", "Em7", "Cmaj7", "D7"],
            "D": ["Dmaj7", "Bm7", "Gmaj7", "A7"],
            "A": ["Amaj7", "F#m7", "Dmaj7", "E7"],
            "E": ["Emaj7", "C#m7", "Amaj7", "B7"],
            "F": ["Fmaj7", "Dm7", "Bbmaj7", "C7"],
            "Bb": ["Bbmaj7", "Gm7", "Ebmaj7", "F7"],
            "Eb": ["Ebmaj7", "Cm7", "Abmaj7", "Bb7"]
        }
    }
    
    return progressions.get(progression_type, progressions["basic"]).get(key, ["C", "Am", "F", "G"])


def create_music_stream(notes: List[str], chords: List[str], tempo_bpm: int = 120) -> stream.Stream:
    """
    Create a music21 stream from notes and chords
    """
    # Create stream
    s = stream.Stream()
    
    # Add tempo
    s.append(tempo.TempoIndication(number=tempo_bpm))
    
    # Add time signature
    s.append(meter.TimeSignature('4/4'))
    
    # Add key signature (default to C major)
    s.append(key.KeySignature(0))
    
    # Add notes
    for note_str in notes:
        if note_str:
            try:
                n = note.Note(note_str)
                s.append(n)
            except:
                # Skip invalid notes
                continue
    
    return s


def generate_midi_file(notes: List[str], chords: List[str], tempo_bpm: int = 120) -> pretty_midi.PrettyMIDI:
    """
    Generate MIDI file from notes and chords
    """
    # Create PrettyMIDI object
    midi = pretty_midi.PrettyMIDI()
    
    # Create instrument
    piano = pretty_midi.Instrument(program=0)  # Acoustic Grand Piano
    
    # Calculate note duration (quarter note = 60/bpm seconds)
    note_duration = 60.0 / tempo_bpm
    
    # Add notes
    current_time = 0.0
    for note_str in notes:
        if note_str:
            try:
                # Convert note to MIDI number
                midi_note = pretty_midi.note_name_to_number(note_str)
                
                # Create note
                note_obj = pretty_midi.Note(
                    velocity=80,
                    pitch=midi_note,
                    start=current_time,
                    end=current_time + note_duration
                )
                piano.notes.append(note_obj)
                
                current_time += note_duration
            except:
                # Skip invalid notes
                continue
    
    # Add instrument to MIDI
    midi.instruments.append(piano)
    
    return midi


def analyze_musical_key(notes: List[str]) -> str:
    """
    Analyze notes to determine the most likely key
    """
    # Count note occurrences
    note_counts = {}
    for note_str in notes:
        if note_str:
            # Extract base note (without octave)
            base_note = re.sub(r'\d+', '', note_str)
            note_counts[base_note] = note_counts.get(base_note, 0) + 1
    
    # Simple key detection based on note frequency
    # This is a basic implementation - could be enhanced with more sophisticated analysis
    if not note_counts:
        return "C"
    
    # Find most common note
    most_common = max(note_counts, key=note_counts.get)
    
    # Map to likely keys
    key_mapping = {
        "C": "C", "G": "G", "D": "D", "A": "A", "E": "E", "F": "F", "Bb": "Bb"
    }
    
    return key_mapping.get(most_common, "C")


def suggest_tempo(notes: List[str]) -> int:
    """
    Suggest appropriate tempo based on note density
    """
    if not notes:
        return 120
    
    # Simple tempo suggestion based on number of notes
    note_count = len(notes)
    
    if note_count < 10:
        return 80  # Slow
    elif note_count < 20:
        return 120  # Moderate
    else:
        return 140  # Fast
