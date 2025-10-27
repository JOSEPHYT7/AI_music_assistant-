"""
API routes for voice processing
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks, UploadFile, File
from pydantic import BaseModel
from typing import Optional
import uuid
import os
from datetime import datetime

from app.models.session import Session
from app.models.voice_result import VoiceResult
from app.tasks.voice_processing import process_voice_task
from app.utils.file_handler import save_uploaded_file

router = APIRouter(prefix="/api", tags=["voice"])


class VoiceResponse(BaseModel):
    """Response model for voice processing"""
    session_id: str
    status: str
    message: str


@router.post("/generateFromVoice", response_model=VoiceResponse)
async def generate_from_voice(
    background_tasks: BackgroundTasks,
    audio: UploadFile = File(...)
):
    """
    Process voice recording and generate musical notation
    """
    # Validate file
    if not audio.filename:
        raise HTTPException(status_code=400, detail="No file provided")
    
    # Check file extension
    file_extension = os.path.splitext(audio.filename)[1].lower()
    if file_extension not in [".wav", ".mp3", ".m4a", ".flac"]:
        raise HTTPException(
            status_code=400, 
            detail="Unsupported audio format. Please use WAV, MP3, M4A, or FLAC"
        )
    
    # Create session
    session_id = str(uuid.uuid4())
    session = Session(
        session_id=session_id,
        session_type="voice",
        status="processing"
    )
    await session.insert()
    
    # Save uploaded file
    file_path = await save_uploaded_file(audio, session_id, "audio")
    
    # Create voice result record
    voice_result = VoiceResult(
        session_id=session_id,
        audio_file_path=file_path
    )
    await voice_result.insert()
    
    # Start background processing
    background_tasks.add_task(process_voice_task, session_id, file_path)
    
    return VoiceResponse(
        session_id=session_id,
        status="processing",
        message="Voice processing started"
    )


@router.get("/voice/{session_id}")
async def get_voice_result(session_id: str):
    """
    Get the result of voice processing
    """
    # Get session
    session = await Session.find_one(Session.session_id == session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Get voice result
    voice_result = await VoiceResult.find_one(
        VoiceResult.session_id == session_id
    )
    if not voice_result:
        raise HTTPException(status_code=404, detail="Voice result not found")
    
    return {
        "session_id": session_id,
        "status": session.status,
        "notes": voice_result.generated_notes,
        "chords": voice_result.chord_progression,
        "key": voice_result.musical_key,
        "tempo": voice_result.tempo,
        "confidence": voice_result.confidence_score,
        "created_at": voice_result.created_at
    }
