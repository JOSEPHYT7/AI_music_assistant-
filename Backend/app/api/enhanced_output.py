"""
Enhanced API endpoints for detailed musical output
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict
import uuid
from datetime import datetime

from app.models.session import Session
from app.models.lyrics_result import LyricsResult
from app.models.voice_result import VoiceResult

router = APIRouter(prefix="/api", tags=["enhanced"])


class EnhancedLyricsResponse(BaseModel):
    """Enhanced response model for lyrics processing"""
    session_id: str
    status: str
    input_lyrics: str
    line_analysis: List[Dict]
    musical_elements: Dict
    generated_files: List[Dict]


class EnhancedVoiceResponse(BaseModel):
    """Enhanced response model for voice processing"""
    session_id: str
    status: str
    transcription: str
    musical_analysis: Dict
    generated_files: List[Dict]


@router.get("/enhanced/lyrics/{session_id}")
async def get_enhanced_lyrics_result(session_id: str):
    """
    Get enhanced lyrics processing result with detailed analysis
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
    
    # Create line-by-line analysis (matching the image format)
    lines = lyrics_result.input_lyrics.split('\n')
    line_analysis = []
    
    # Parse notes and chords for each line
    notes_list = lyrics_result.generated_notes.split() if lyrics_result.generated_notes else []
    chords_list = lyrics_result.chord_progression.split(' - ') if lyrics_result.chord_progression else []
    
    current_note_index = 0
    for i, line in enumerate(lines):
        if line.strip():
            words = line.split()
            line_notes = []
            
            # Assign notes to words
            for word in words:
                if current_note_index < len(notes_list):
                    line_notes.append(notes_list[current_note_index])
                    current_note_index += 1
            
            # Assign chords to line
            line_chords = chords_list[i % len(chords_list)] if chords_list else "C"
            
            line_analysis.append({
                "line": line.strip(),
                "notes": " ".join(line_notes),
                "chords": line_chords
            })
    
    # Musical elements
    musical_elements = {
        "key": lyrics_result.musical_key,
        "tempo": lyrics_result.tempo,
        "time_signature": lyrics_result.time_signature,
        "mood": lyrics_result.mood,
        "genre": lyrics_result.genre,
        "all_notes": lyrics_result.generated_notes,
        "chord_progression": lyrics_result.chord_progression
    }
    
    # Generated files (would be populated from GeneratedFile model)
    generated_files = [
        {
            "type": "pdf",
            "name": f"{session_id}_sheet_music.pdf",
            "description": "Sheet music in PDF format"
        },
        {
            "type": "midi",
            "name": f"{session_id}_music.mid",
            "description": "MIDI file for playback"
        },
        {
            "type": "musicxml",
            "name": f"{session_id}_music.musicxml",
            "description": "MusicXML for music software"
        }
    ]
    
    return EnhancedLyricsResponse(
        session_id=session_id,
        status=session.status,
        input_lyrics=lyrics_result.input_lyrics,
        line_analysis=line_analysis,
        musical_elements=musical_elements,
        generated_files=generated_files
    )


@router.get("/enhanced/voice/{session_id}")
async def get_enhanced_voice_result(session_id: str):
    """
    Get enhanced voice processing result with detailed analysis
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
    
    # Musical analysis
    musical_analysis = {
        "transcription": voice_result.transcription_text,
        "transcription_confidence": voice_result.transcription_confidence,
        "notes": voice_result.generated_notes,
        "chords": voice_result.chord_progression,
        "key": voice_result.musical_key,
        "tempo": voice_result.tempo,
        "rhythm_pattern": voice_result.rhythm_pattern,
        "confidence": voice_result.confidence_score,
        "pitch_accuracy": voice_result.pitch_accuracy,
        "duration": voice_result.audio_duration,
        "musical_phrases": voice_result.musical_phrases or []
    }
    
    # Generated files
    generated_files = [
        {
            "type": "pdf",
            "name": f"{session_id}_sheet_music.pdf",
            "description": "Sheet music in PDF format"
        },
        {
            "type": "midi",
            "name": f"{session_id}_music.mid",
            "description": "MIDI file for playback"
        },
        {
            "type": "musicxml",
            "name": f"{session_id}_music.musicxml",
            "description": "MusicXML for music software"
        }
    ]
    
    return EnhancedVoiceResponse(
        session_id=session_id,
        status=session.status,
        transcription=voice_result.transcription_text or "",
        musical_analysis=musical_analysis,
        generated_files=generated_files
    )


@router.get("/enhanced/lyrics/{session_id}/piano-keyboard")
async def get_piano_keyboard_visualization(session_id: str):
    """
    Get piano keyboard visualization for lyrics
    """
    # Get lyrics result
    lyrics_result = await LyricsResult.find_one(
        LyricsResult.session_id == session_id
    )
    if not lyrics_result:
        raise HTTPException(status_code=404, detail="Lyrics result not found")
    
    # Create piano keyboard visualization
    notes = lyrics_result.generated_notes.split() if lyrics_result.generated_notes else []
    
    # Piano keyboard layout (simplified)
    piano_keys = []
    for i in range(3):  # 3 octaves
        octave_notes = ['C', 'D', 'E', 'F', 'G', 'A', 'B']
        for note in octave_notes:
            piano_keys.append({
                "note": f"{note}{4+i}",
                "type": "white",
                "highlighted": f"{note}{4+i}" in notes
            })
    
    return {
        "session_id": session_id,
        "piano_keyboard": piano_keys,
        "highlighted_notes": notes,
        "key_signature": lyrics_result.musical_key
    }


@router.get("/enhanced/voice/{session_id}/waveform")
async def get_waveform_analysis(session_id: str):
    """
    Get waveform analysis for voice input
    """
    # Get voice result
    voice_result = await VoiceResult.find_one(
        VoiceResult.session_id == session_id
    )
    if not voice_result:
        raise HTTPException(status_code=404, detail="Voice result not found")
    
    # This would typically include actual waveform data
    # For now, return basic analysis
    return {
        "session_id": session_id,
        "duration": voice_result.audio_duration,
        "tempo": voice_result.tempo,
        "rhythm_pattern": voice_result.rhythm_pattern,
        "confidence": voice_result.confidence_score,
        "transcription": voice_result.transcription_text
    }
