#!/usr/bin/env python3
"""
Simplified FastAPI server for testing without full dependencies
"""
from fastapi import FastAPI, HTTPException, UploadFile, File, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import uuid
import json
import os
from datetime import datetime

# Create FastAPI app
app = FastAPI(
    title="AI Music Assistant API",
    version="1.0.0",
    description="Simplified version for testing"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response models
class LyricsRequest(BaseModel):
    lyrics: str

class LyricsResponse(BaseModel):
    session_id: str
    status: str
    message: str

class VoiceResponse(BaseModel):
    session_id: str
    status: str
    message: str

# In-memory storage for demo
sessions = {}
results = {}

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "AI Music Assistant API - Simplified Version",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health"
    }

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }

@app.get("/api/status")
async def system_status():
    """System status"""
    return {
        "status": "operational",
        "timestamp": datetime.utcnow().isoformat(),
        "sessions": len(sessions),
        "results": len(results)
    }

@app.post("/api/generateFromLyrics", response_model=LyricsResponse)
async def generate_from_lyrics(request: LyricsRequest):
    """Process lyrics and generate musical notes"""
    if not request.lyrics.strip():
        raise HTTPException(status_code=400, detail="Lyrics cannot be empty")
    
    # Create session
    session_id = str(uuid.uuid4())
    sessions[session_id] = {
        "session_id": session_id,
        "session_type": "lyrics",
        "status": "processing",
        "created_at": datetime.utcnow().isoformat()
    }
    
    # Simulate processing (in real version, this would be a background task)
    import time
    time.sleep(2)  # Simulate processing time
    
    # Generate mock results
    mock_notes = "C4 D4 E4 F4 G4 A4 B4 C5"
    mock_chords = "C - Am - F - G"
    
    # Store results
    results[session_id] = {
        "session_id": session_id,
        "notes": mock_notes,
        "chords": mock_chords,
        "key": "C",
        "tempo": 120,
        "status": "completed",
        "created_at": datetime.utcnow().isoformat()
    }
    
    # Update session
    sessions[session_id]["status"] = "completed"
    
    return LyricsResponse(
        session_id=session_id,
        status="completed",
        message="Lyrics processing completed"
    )

@app.post("/api/generateFromVoice", response_model=VoiceResponse)
async def generate_from_voice(audio: UploadFile = File(...)):
    """Process voice recording and generate musical notation"""
    if not audio.filename:
        raise HTTPException(status_code=400, detail="No file provided")
    
    # Create session
    session_id = str(uuid.uuid4())
    sessions[session_id] = {
        "session_id": session_id,
        "session_type": "voice",
        "status": "processing",
        "created_at": datetime.utcnow().isoformat()
    }
    
    # Simulate processing
    import time
    time.sleep(3)  # Simulate processing time
    
    # Generate mock results
    mock_notes = "G4 A4 B4 C5 D5 C5 B4 A4 G4"
    mock_chords = "G - C - D - G"
    
    # Store results
    results[session_id] = {
        "session_id": session_id,
        "notes": mock_notes,
        "chords": mock_chords,
        "key": "G",
        "tempo": 140,
        "confidence": 0.85,
        "status": "completed",
        "created_at": datetime.utcnow().isoformat()
    }
    
    # Update session
    sessions[session_id]["status"] = "completed"
    
    return VoiceResponse(
        session_id=session_id,
        status="completed",
        message="Voice processing completed"
    )

@app.get("/api/lyrics/{session_id}")
async def get_lyrics_result(session_id: str):
    """Get lyrics processing result"""
    if session_id not in results:
        raise HTTPException(status_code=404, detail="Session not found")
    
    result = results[session_id]
    return {
        "session_id": session_id,
        "status": result["status"],
        "notes": result["notes"],
        "chords": result["chords"],
        "key": result["key"],
        "tempo": result["tempo"],
        "created_at": result["created_at"]
    }

@app.get("/api/voice/{session_id}")
async def get_voice_result(session_id: str):
    """Get voice processing result"""
    if session_id not in results:
        raise HTTPException(status_code=404, detail="Session not found")
    
    result = results[session_id]
    return {
        "session_id": session_id,
        "status": result["status"],
        "notes": result["notes"],
        "chords": result["chords"],
        "key": result["key"],
        "tempo": result["tempo"],
        "confidence": result.get("confidence", 0.0),
        "created_at": result["created_at"]
    }

if __name__ == "__main__":
    import uvicorn
    print("🎵 Starting AI Music Assistant API (Simplified Version)")
    print("📖 API Documentation: http://localhost:8000/docs")
    print("❤️  Health Check: http://localhost:8000/api/health")
    print("🛑 Press Ctrl+C to stop")
    
    uvicorn.run(
        "simple_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
