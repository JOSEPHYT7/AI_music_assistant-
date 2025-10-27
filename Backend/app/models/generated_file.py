"""
Generated file model for tracking created files
"""
from datetime import datetime
from typing import Optional, Literal
from beanie import Document
from pydantic import Field


class GeneratedFile(Document):
    """Model for tracking generated files (PDF, MIDI, MusicXML)"""
    
    session_id: str = Field(..., index=True)
    file_type: Literal["pdf", "midi", "musicxml", "audio"] = Field(...)
    file_path: str = Field(...)
    file_size: int = Field(...)
    mime_type: str = Field(...)
    download_url: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    expires_at: Optional[datetime] = None
    
    class Settings:
        name = "generated_files"
        indexes = [
            "session_id",
            "file_type",
            "created_at",
            "expires_at"
        ]
