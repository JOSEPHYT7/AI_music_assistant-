"""
API routes for lyrics processing
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional
import uuid
from datetime import datetime

from app.models.session import Session
from app.models.lyrics_result import LyricsResult
from app.tasks.lyrics_processing import process_lyrics_task

router = APIRouter(prefix="/api", tags=["lyrics"])


class LyricsRequest(BaseModel):
    """Request model for lyrics processing"""
    lyrics: str


class LyricsResponse(BaseModel):
    """Response model for lyrics processing"""
    session_id: str
    status: str
    message: str


@router.post("/generateFromLyrics", response_model=LyricsResponse)
async def generate_from_lyrics(
    request: LyricsRequest,
    background_tasks: BackgroundTasks
):
    """
    Process lyrics and generate musical notes and chords
    """
    if not request.lyrics.strip():
        raise HTTPException(status_code=400, detail="Lyrics cannot be empty")
    
    # Create session
    session_id = str(uuid.uuid4())
    session = Session(
        session_id=session_id,
        session_type="lyrics",
        status="processing"
    )
    await session.insert()
    
    # Create lyrics result record
    lyrics_result = LyricsResult(
        session_id=session_id,
        input_lyrics=request.lyrics.strip()
    )
    await lyrics_result.insert()
    
    # Start background processing
    background_tasks.add_task(process_lyrics_task, session_id, request.lyrics)
    
    return LyricsResponse(
        session_id=session_id,
        status="processing",
        message="Lyrics processing started"
    )


@router.get("/lyrics/{session_id}")
async def get_lyrics_result(session_id: str):
    """
    Get the result of lyrics processing
    """
    # Get session
    session = await Session.find_one(Session.session_id == session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Get lyrics result
    lyrics_result = await LyricsResult.find_one(
        LyricsResult.session_id == session_id
    )
    if not lyrics_result:
        raise HTTPException(status_code=404, detail="Lyrics result not found")
    
    return {
        "session_id": session_id,
        "status": session.status,
        "notes": lyrics_result.generated_notes,
        "chords": lyrics_result.chord_progression,
        "key": lyrics_result.musical_key,
        "tempo": lyrics_result.tempo,
        "created_at": lyrics_result.created_at
    }
