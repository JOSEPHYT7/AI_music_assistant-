"""
Celery task for processing voice recordings
"""
from celery import current_task
from app.core.celery_app import celery_app
from app.models.session import Session
from app.models.voice_result import VoiceResult
from app.models.generated_file import GeneratedFile
from app.ml.audio_processing.pitch_detection import PitchDetector, NoteExtractor
from app.ml.audio_processing.whisper_transcription import WhisperTranscriber
from app.ml.sheet_music.pdf_generator import SheetMusicPDFGenerator
from app.utils.file_handler import get_file_url, get_file_size, get_mime_type
from app.utils.audio_utils import get_audio_duration
import os


@celery_app.task(bind=True)
def process_voice_task(self, session_id: str, audio_file_path: str):
    """
    Process voice recording and generate musical notation
    
    Args:
        session_id: Session ID for tracking
        audio_file_path: Path to uploaded audio file
    """
    try:
        # Update task progress
        self.update_state(state='PROGRESS', meta={'status': 'Loading audio file...'})
        
        # Initialize components
        pitch_detector = PitchDetector()
        note_extractor = NoteExtractor()
        whisper_transcriber = WhisperTranscriber()
        
        # Update progress
        self.update_state(state='PROGRESS', meta={'status': 'Transcribing audio with Whisper...'})
        
        # Transcribe audio with Whisper
        transcription = whisper_transcriber.transcribe_audio(audio_file_path)
        
        # Update progress
        self.update_state(state='PROGRESS', meta={'status': 'Analyzing audio...'})
        
        # Detect notes from audio
        notes, confidence, tempo = pitch_detector.detect_notes(audio_file_path)
        
        # Extract detailed note information
        detailed_notes = note_extractor.extract_notes_with_timing(audio_file_path)
        
        # Get audio duration
        duration = get_audio_duration(audio_file_path)
        
        # Update progress
        self.update_state(state='PROGRESS', meta={'status': 'Detecting chords...'})
        
        # Detect chord progression
        detected_chords = pitch_detector.detect_chords(audio_file_path)
        
        # Analyze rhythm pattern from transcription
        rhythm_analysis = whisper_transcriber.analyze_rhythm_pattern(transcription)
        
        # Extract musical phrases
        musical_phrases = whisper_transcriber.extract_musical_phrases(transcription)
        
        # Update progress
        self.update_state(state='PROGRESS', meta={'status': 'Generating sheet music...'})
        
        # Generate files
        pdf_generator = SheetMusicPDFGenerator()
        
        # Create output directories
        pdf_dir = "uploads/generated/pdfs"
        midi_dir = "uploads/generated/midi"
        musicxml_dir = "uploads/generated/musicxml"
        
        for dir_path in [pdf_dir, midi_dir, musicxml_dir]:
            os.makedirs(dir_path, exist_ok=True)
        
        # Generate PDF
        pdf_filename = f"{session_id}_sheet_music.pdf"
        pdf_path = os.path.join(pdf_dir, pdf_filename)
        pdf_generator.generate_pdf(
            notes=notes,
            chords=detected_chords[:4] if detected_chords else ["C", "Am", "F", "G"],
            key_signature="C",  # Default key
            tempo_bpm=int(tempo),
            title="Generated from Voice",
            output_path=pdf_path
        )
        
        # Generate MIDI
        midi_filename = f"{session_id}_music.mid"
        midi_path = os.path.join(midi_dir, midi_filename)
        pdf_generator.generate_midi_file(
            notes=notes,
            chords=detected_chords[:4] if detected_chords else ["C", "Am", "F", "G"],
            tempo_bpm=int(tempo),
            output_path=midi_path
        )
        
        # Generate MusicXML
        musicxml_filename = f"{session_id}_music.musicxml"
        musicxml_path = os.path.join(musicxml_dir, musicxml_filename)
        pdf_generator.generate_musicxml(
            notes=notes,
            chords=detected_chords[:4] if detected_chords else ["C", "Am", "F", "G"],
            key_signature="C",
            tempo_bpm=int(tempo),
            output_path=musicxml_path
        )
        
        # Update progress
        self.update_state(state='PROGRESS', meta={'status': 'Saving results...'})
        
        # Update voice result
        voice_result = await VoiceResult.find_one(VoiceResult.session_id == session_id)
        if voice_result:
            voice_result.audio_duration = duration
            voice_result.generated_notes = " ".join(notes)
            voice_result.chord_progression = " - ".join(detected_chords[:4]) if detected_chords else "C - Am - F - G"
            voice_result.musical_key = "C"  # Default key
            voice_result.tempo = int(tempo)
            voice_result.time_signature = "4/4"
            voice_result.confidence_score = confidence
            voice_result.pitch_accuracy = confidence
            # Enhanced fields
            voice_result.transcription_text = transcription.get("text", "")
            voice_result.transcription_confidence = transcription.get("confidence", 0.0)
            voice_result.rhythm_pattern = rhythm_analysis.get("pattern", "unknown")
            voice_result.musical_phrases = musical_phrases
            voice_result.whisper_analysis = {
                "transcription": transcription,
                "rhythm_analysis": rhythm_analysis,
                "phrases": musical_phrases
            }
            await voice_result.save()
        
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
            'chords': " - ".join(detected_chords[:4]) if detected_chords else "C - Am - F - G",
            'key': "C",
            'tempo': int(tempo),
            'confidence': confidence,
            'duration': duration,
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
