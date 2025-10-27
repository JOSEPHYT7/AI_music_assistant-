"""
Lyrics processing result model
"""
from datetime import datetime
from typing import Optional, List
from beanie import Document
from pydantic import Field


class LyricsResult(Document):
    """Model for storing lyrics processing results"""
    
    session_id: str = Field(..., index=True)
    input_lyrics: str = Field(...)
    generated_notes: Optional[str] = None
    chord_progression: Optional[str] = None
    musical_key: Optional[str] = None
    tempo: Optional[int] = None
    time_signature: Optional[str] = None
    mood: Optional[str] = None
    genre: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "lyrics_results"
        indexes = [
            "session_id",
            "created_at"
        ]
