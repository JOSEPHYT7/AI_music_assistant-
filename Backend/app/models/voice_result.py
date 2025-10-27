"""
Voice processing result model
"""
from datetime import datetime
from typing import Optional, List
from beanie import Document
from pydantic import Field


class VoiceResult(Document):
    """Model for storing voice processing results"""
    
    session_id: str = Field(..., index=True)
    audio_file_path: Optional[str] = None
    audio_duration: Optional[float] = None
    generated_notes: Optional[str] = None
    chord_progression: Optional[str] = None
    musical_key: Optional[str] = None
    tempo: Optional[int] = None
    time_signature: Optional[str] = None
    confidence_score: Optional[float] = None
    pitch_accuracy: Optional[float] = None
    # New fields for enhanced analysis
    transcription_text: Optional[str] = None
    transcription_confidence: Optional[float] = None
    rhythm_pattern: Optional[str] = None
    musical_phrases: Optional[List[Dict]] = None
    whisper_analysis: Optional[Dict] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "voice_results"
        indexes = [
            "session_id",
            "created_at"
        ]
