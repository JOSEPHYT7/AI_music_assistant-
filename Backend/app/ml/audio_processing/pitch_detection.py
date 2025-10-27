"""
Advanced pitch detection and note extraction from audio
"""
import numpy as np
import librosa
from typing import List, Tuple, Optional
from scipy import signal
from app.utils.audio_utils import preprocess_audio, extract_pitch, extract_notes_from_pitch


class PitchDetector:
    """Advanced pitch detection using multiple algorithms"""
    
    def __init__(self, sr: int = 22050):
        self.sr = sr
        self.hop_length = 512
    
    def detect_notes(self, audio_path: str) -> Tuple[List[str], float, float]:
        """
        Detect musical notes from audio file
        
        Returns:
            notes: List of detected notes
            confidence: Confidence score (0-1)
            tempo: Detected tempo
        """
        # Load and preprocess audio
        y, sr = librosa.load(audio_path, sr=self.sr)
        y = preprocess_audio(y, sr)
        
        # Extract pitch using multiple methods
        f0_pyin, voiced_flag = extract_pitch(y, sr)
        
        # Convert to notes
        notes = extract_notes_from_pitch(f0_pyin, sr, self.hop_length)
        
        # Calculate confidence based on voiced frames
        confidence = np.mean(voiced_flag) if len(voiced_flag) > 0 else 0.0
        
        # Detect tempo
        tempo = librosa.beat.beat_track(y=y, sr=sr)[0]
        
        return notes, confidence, tempo
    
    def detect_chords(self, audio_path: str) -> List[str]:
        """
        Detect chord progression from audio
        """
        y, sr = librosa.load(audio_path, sr=self.sr)
        
        # Extract chroma features
        chroma = librosa.feature.chroma_stft(y=y, sr=sr)
        
        # Simple chord detection based on chroma peaks
        chords = []
        for frame in chroma.T:
            # Find the strongest chroma bins
            top_indices = np.argsort(frame)[-3:]  # Top 3 chroma bins
            
            # Map to chord names (simplified)
            chord_name = self._chroma_to_chord(top_indices)
            chords.append(chord_name)
        
        return chords
    
    def _chroma_to_chord(self, chroma_indices: np.ndarray) -> str:
        """
        Convert chroma indices to chord name
        """
        # Basic chord mapping
        chord_map = {
            (0, 4, 7): "C",      # C major
            (0, 3, 7): "Cm",    # C minor
            (2, 5, 9): "D",     # D major
            (2, 5, 8): "Dm",    # D minor
            (4, 7, 11): "E",    # E major
            (4, 7, 10): "Em",   # E minor
            (5, 9, 0): "F",     # F major
            (7, 11, 2): "G",    # G major
            (9, 0, 4): "A",     # A major
            (9, 0, 3): "Am",    # A minor
            (11, 2, 6): "B",    # B major
            (11, 2, 5): "Bm",   # B minor
        }
        
        # Find closest match
        for chord_indices, chord_name in chord_map.items():
            if set(chroma_indices) == set(chord_indices):
                return chord_name
        
        return "C"  # Default to C major


class NoteExtractor:
    """Extract musical notes from audio with high accuracy"""
    
    def __init__(self):
        self.min_freq = 80  # Minimum frequency (Hz)
        self.max_freq = 2000  # Maximum frequency (Hz)
    
    def extract_notes_with_timing(self, audio_path: str) -> List[dict]:
        """
        Extract notes with timing information
        
        Returns:
            List of dictionaries with note, start_time, end_time, velocity
        """
        y, sr = librosa.load(audio_path, sr=22050)
        
        # Onset detection
        onsets = librosa.onset.onset_detect(y=y, sr=sr, units='time')
        
        # Pitch detection for each onset
        notes = []
        for i, onset_time in enumerate(onsets):
            # Get audio segment around onset
            start_sample = int(onset_time * sr)
            end_sample = min(start_sample + int(0.5 * sr), len(y))
            
            segment = y[start_sample:end_sample]
            
            # Extract pitch for this segment
            f0, voiced_flag = extract_pitch(segment, sr)
            
            if len(f0) > 0 and not np.isnan(f0[0]) and f0[0] > 0:
                # Convert to note
                midi_note = librosa.hz_to_midi(f0[0])
                note_name = librosa.midi_to_note(midi_note, octave=True)
                
                # Calculate end time
                end_time = onset_time + 0.5  # Assume 0.5 second duration
                if i < len(onsets) - 1:
                    end_time = min(end_time, onsets[i + 1])
                
                notes.append({
                    'note': note_name,
                    'start_time': onset_time,
                    'end_time': end_time,
                    'velocity': 80,  # Default velocity
                    'confidence': float(np.mean(voiced_flag)) if len(voiced_flag) > 0 else 0.0
                })
        
        return notes
