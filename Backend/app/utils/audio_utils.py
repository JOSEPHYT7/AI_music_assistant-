"""
Audio processing utilities
"""
import librosa
import numpy as np
from typing import Tuple, Optional
import soundfile as sf
from scipy import signal


def load_audio(file_path: str, sr: int = 22050) -> Tuple[np.ndarray, int]:
    """
    Load audio file with librosa
    """
    y, sr = librosa.load(file_path, sr=sr)
    return y, sr


def preprocess_audio(audio: np.ndarray, sr: int) -> np.ndarray:
    """
    Preprocess audio for better pitch detection
    """
    # Normalize audio
    audio = librosa.util.normalize(audio)
    
    # Remove silence
    audio, _ = librosa.effects.trim(audio, top_db=20)
    
    # Apply high-pass filter to remove low-frequency noise
    audio = signal.sosfilt(signal.butter(4, 80, btype='high', fs=sr, output='sos'), audio)
    
    return audio


def extract_pitch(audio: np.ndarray, sr: int) -> Tuple[np.ndarray, np.ndarray]:
    """
    Extract pitch using PYIN algorithm
    """
    # Extract pitch using PYIN (more accurate than YIN)
    f0, voiced_flag, voiced_probs = librosa.pyin(
        audio,
        fmin=librosa.note_to_hz('C2'),
        fmax=librosa.note_to_hz('C7'),
        sr=sr
    )
    
    return f0, voiced_flag


def extract_notes_from_pitch(f0: np.ndarray, sr: int, hop_length: int = 512) -> list:
    """
    Convert pitch frequencies to musical notes
    """
    notes = []
    
    for freq in f0:
        if not np.isnan(freq) and freq > 0:
            # Convert frequency to MIDI note number
            midi_note = librosa.hz_to_midi(freq)
            
            # Convert MIDI note to note name
            note_name = librosa.midi_to_note(midi_note, octave=True)
            notes.append(note_name)
    
    return notes


def detect_tempo(audio: np.ndarray, sr: int) -> float:
    """
    Detect tempo of the audio
    """
    tempo, _ = librosa.beat.beat_track(y=audio, sr=sr)
    return float(tempo)


def extract_chroma_features(audio: np.ndarray, sr: int) -> np.ndarray:
    """
    Extract chroma features for chord detection
    """
    chroma = librosa.feature.chroma_stft(y=audio, sr=sr)
    return chroma


def detect_key(audio: np.ndarray, sr: int) -> str:
    """
    Detect musical key using chroma features
    """
    chroma = extract_chroma_features(audio, sr)
    
    # Get the most prominent chroma features
    chroma_mean = np.mean(chroma, axis=1)
    key_index = np.argmax(chroma_mean)
    
    # Map to key names
    keys = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    return keys[key_index]


def get_audio_duration(file_path: str) -> float:
    """
    Get duration of audio file in seconds
    """
    y, sr = librosa.load(file_path, sr=None)
    return len(y) / sr
