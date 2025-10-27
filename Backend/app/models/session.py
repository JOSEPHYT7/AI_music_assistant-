"""
Session model for tracking user requests
"""
from datetime import datetime
from typing import Optional, Literal
from beanie import Document
from pydantic import Field


class Session(Document):
    """Session model for tracking processing requests"""
    
    session_id: str = Field(..., unique=True, index=True)
    session_type: Literal["lyrics", "voice"] = Field(...)
    status: Literal["processing", "completed", "failed"] = Field(default="processing")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    error_message: Optional[str] = None
    
    class Settings:
        name = "sessions"
        indexes = [
            "session_id",
            "session_type",
            "status",
            "created_at"
        ]
