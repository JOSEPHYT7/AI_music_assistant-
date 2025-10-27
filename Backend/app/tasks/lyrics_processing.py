"""
Celery task for processing lyrics
"""
from celery import current_task
from app.core.celery_app import celery_app
from app.models.session import Session
from app.models.lyrics_result import LyricsResult
from app.models.generated_file import GeneratedFile
from app.ml.music_generation.lyrics_analyzer import LyricsAnalyzer
from app.ml.sheet_music.pdf_generator import SheetMusicPDFGenerator
from app.utils.file_handler import get_file_url, get_file_size, get_mime_type
import os
import uuid


@celery_app.task(bind=True)
def process_lyrics_task(self, session_id: str, lyrics: str):
    """
    Process lyrics and generate musical elements
    
    Args:
        session_id: Session ID for tracking
        lyrics: Input lyrics text
    """
    try:
        # Update task progress
        self.update_state(state='PROGRESS', meta={'status': 'Analyzing lyrics...'})
        
        # Initialize analyzer
        analyzer = LyricsAnalyzer()
        
        # Analyze lyrics with enhanced analysis
        analysis = analyzer.generate_enhanced_analysis(lyrics)
        
        # Update progress
        self.update_state(state='PROGRESS', meta={'status': 'Generating musical elements...'})
        
        # Extract results
        notes = analysis['melody_notes']
        chords = analysis['chord_progression']
        key_signature = analysis['key']
        tempo = analysis['tempo']
        line_analysis = analysis.get('line_analysis', [])
        
        # Update progress
        self.update_state(state='PROGRESS', meta={'status': 'Generating sheet music...'})
        
        # Generate files
        pdf_generator = SheetMusicPDFGenerator()
        
        # Create output directory
        output_dir = f"uploads/generated/pdfs"
        os.makedirs(output_dir, exist_ok=True)
        
        # Generate PDF
        pdf_filename = f"{session_id}_sheet_music.pdf"
        pdf_path = os.path.join(output_dir, pdf_filename)
        pdf_generator.generate_pdf(
            notes=notes,
            chords=chords,
            key_signature=key_signature,
            tempo_bpm=tempo,
            title="Generated from Lyrics",
            output_path=pdf_path
        )
        
        # Generate MIDI
        midi_dir = f"uploads/generated/midi"
        os.makedirs(midi_dir, exist_ok=True)
        midi_filename = f"{session_id}_music.mid"
        midi_path = os.path.join(midi_dir, midi_filename)
        pdf_generator.generate_midi_file(
            notes=notes,
            chords=chords,
            tempo_bpm=tempo,
            output_path=midi_path
        )
        
        # Generate MusicXML
        musicxml_dir = f"uploads/generated/musicxml"
        os.makedirs(musicxml_dir, exist_ok=True)
        musicxml_filename = f"{session_id}_music.musicxml"
        musicxml_path = os.path.join(musicxml_dir, musicxml_filename)
        pdf_generator.generate_musicxml(
            notes=notes,
            chords=chords,
            key_signature=key_signature,
            tempo_bpm=tempo,
            output_path=musicxml_path
        )
        
        # Update progress
        self.update_state(state='PROGRESS', meta={'status': 'Saving results...'})
        
        # Update lyrics result
        lyrics_result = await LyricsResult.find_one(LyricsResult.session_id == session_id)
        if lyrics_result:
            lyrics_result.generated_notes = " ".join(notes)
            lyrics_result.chord_progression = " - ".join(chords)
            lyrics_result.musical_key = key_signature
            lyrics_result.tempo = tempo
            lyrics_result.time_signature = "4/4"
            lyrics_result.mood = analysis['emotion']
            lyrics_result.genre = "Generated"
            await lyrics_result.save()
        
        # Create generated file records
        files_to_create = [
            (pdf_path, "pdf", "application/pdf"),
            (midi_path, "midi", "audio/midi"),
        ]
        
        for file_path, file_type, mime_type in files_to_create:
            if os.path.exists(file_path):
                generated_file = GeneratedFile(
                    session_id=session_id,
                    file_type=file_type,
                    file_path=file_path,
                    file_size=get_file_size(file_path),
                    mime_type=mime_type,
                    download_url=get_file_url(file_path)
                )
                await generated_file.insert()
        
        # Update session status
        session = await Session.find_one(Session.session_id == session_id)
        if session:
            session.status = "completed"
            await session.save()
        
        return {
            'status': 'completed',
            'notes': " ".join(notes),
            'chords': " - ".join(chords),
            'key': key_signature,
            'tempo': tempo,
            'pdf_url': get_file_url(pdf_path),
            'midi_url': get_file_url(midi_path)
        }
        
    except Exception as e:
        # Update session status to failed
        session = await Session.find_one(Session.session_id == session_id)
        if session:
            session.status = "failed"
            session.error_message = str(e)
            await session.save()
        
        # Re-raise exception
        raise self.retry(exc=e, countdown=60, max_retries=3)
