"""
Whisper ASR integration for voice transcription
"""
import whisper
import torch
import numpy as np
from typing import List, Dict, Tuple, Optional
import librosa
from app.utils.audio_utils import preprocess_audio


class WhisperTranscriber:
    """Whisper ASR for voice transcription and music analysis"""
    
    def __init__(self, model_size: str = "base"):
        """
        Initialize Whisper model
        
        Args:
            model_size: Whisper model size (tiny, base, small, medium, large)
        """
        self.model_size = model_size
        self.model = None
        self._load_model()
    
    def _load_model(self):
        """Load Whisper model"""
        try:
            self.model = whisper.load_model(self.model_size)
            print(f"✅ Whisper {self.model_size} model loaded successfully")
        except Exception as e:
            print(f"❌ Error loading Whisper model: {e}")
            # Fallback to tiny model
            self.model = whisper.load_model("tiny")
    
    def transcribe_audio(self, audio_path: str) -> Dict:
        """
        Transcribe audio using Whisper
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Dictionary with transcription results
        """
        try:
            # Load audio
            audio, sr = librosa.load(audio_path, sr=16000)  # Whisper expects 16kHz
            
            # Transcribe with Whisper
            result = self.model.transcribe(
                audio,
                language="en",  # Can be made configurable
                word_timestamps=True,
                fp16=False  # Use fp32 for better compatibility
            )
            
            return {
                "text": result["text"],
                "language": result["language"],
                "segments": result.get("segments", []),
                "words": self._extract_words_with_timing(result),
                "confidence": self._calculate_confidence(result)
            }
            
        except Exception as e:
            print(f"❌ Error in Whisper transcription: {e}")
            return {
                "text": "",
                "language": "en",
                "segments": [],
                "words": [],
                "confidence": 0.0
            }
    
    def _extract_words_with_timing(self, result: Dict) -> List[Dict]:
        """Extract words with timing information"""
        words = []
        
        for segment in result.get("segments", []):
            for word_info in segment.get("words", []):
                words.append({
                    "word": word_info["word"].strip(),
                    "start": word_info["start"],
                    "end": word_info["end"],
                    "confidence": word_info.get("probability", 0.0)
                })
        
        return words
    
    def _calculate_confidence(self, result: Dict) -> float:
        """Calculate overall confidence score"""
        segments = result.get("segments", [])
        if not segments:
            return 0.0
        
        # Calculate average confidence from segments
        total_confidence = 0.0
        total_duration = 0.0
        
        for segment in segments:
            duration = segment.get("end", 0) - segment.get("start", 0)
            confidence = segment.get("avg_logprob", 0.0)
            
            total_confidence += confidence * duration
            total_duration += duration
        
        if total_duration > 0:
            return max(0.0, min(1.0, (total_confidence / total_duration + 1) / 2))
        
        return 0.0
    
    def extract_musical_phrases(self, transcription: Dict) -> List[Dict]:
        """
        Extract musical phrases from transcription
        """
        words = transcription.get("words", [])
        phrases = []
        
        # Group words into phrases (simple approach)
        current_phrase = []
        phrase_start = None
        
        for word_info in words:
            if phrase_start is None:
                phrase_start = word_info["start"]
            
            current_phrase.append(word_info["word"])
            
            # End phrase on punctuation or long pause
            if (word_info["word"].endswith(('.', '!', '?', ',', ';')) or 
                len(current_phrase) >= 8):  # Max 8 words per phrase
                
                phrases.append({
                    "text": " ".join(current_phrase),
                    "start": phrase_start,
                    "end": word_info["end"],
                    "words": current_phrase.copy()
                })
                
                current_phrase = []
                phrase_start = None
        
        # Add remaining words as final phrase
        if current_phrase:
            phrases.append({
                "text": " ".join(current_phrase),
                "start": phrase_start,
                "end": words[-1]["end"] if words else 0,
                "words": current_phrase
            })
        
        return phrases
    
    def analyze_rhythm_pattern(self, transcription: Dict) -> Dict:
        """
        Analyze rhythm pattern from transcription
        """
        words = transcription.get("words", [])
        
        if not words:
            return {"pattern": "unknown", "tempo_estimate": 120}
        
        # Calculate intervals between words
        intervals = []
        for i in range(1, len(words)):
            interval = words[i]["start"] - words[i-1]["end"]
            intervals.append(interval)
        
        if not intervals:
            return {"pattern": "unknown", "tempo_estimate": 120}
        
        # Analyze rhythm
        avg_interval = np.mean(intervals)
        interval_std = np.std(intervals)
        
        # Determine rhythm pattern
        if interval_std < 0.1:  # Very regular
            pattern = "regular"
        elif interval_std < 0.3:  # Moderately regular
            pattern = "moderate"
        else:  # Irregular
            pattern = "irregular"
        
        # Estimate tempo based on word intervals
        tempo_estimate = int(60 / avg_interval) if avg_interval > 0 else 120
        tempo_estimate = max(60, min(180, tempo_estimate))  # Clamp between 60-180 BPM
        
        return {
            "pattern": pattern,
            "tempo_estimate": tempo_estimate,
            "avg_interval": avg_interval,
            "rhythm_consistency": 1.0 - (interval_std / avg_interval) if avg_interval > 0 else 0.0
        }
