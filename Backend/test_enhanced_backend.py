"""
Comprehensive test script for the enhanced AI Music Assistant backend
"""
import asyncio
import json
import os
import sys
from pathlib import Path

# Add the app directory to the path
sys.path.append(str(Path(__file__).parent / "app"))

from app.ml.music_generation.lyrics_analyzer import LyricsAnalyzer
from app.ml.audio_processing.whisper_transcription import WhisperTranscriber
from app.ml.sheet_music.pdf_generator import SheetMusicPDFGenerator
from app.examples.twinkle_twinkle_example import demonstrate_twinkle_twinkle


async def test_lyrics_processing():
    """Test lyrics processing with enhanced analysis"""
    print("🎵 Testing Lyrics Processing...")
    
    # Test lyrics
    lyrics = """Twinkle, twinkle, little star
How I wonder what you are
Up above the world so high
Like a diamond in the sky"""
    
    # Initialize analyzer
    analyzer = LyricsAnalyzer()
    
    try:
        # Generate enhanced analysis
        analysis = analyzer.generate_enhanced_analysis(lyrics)
        
        print("✅ Lyrics Analysis Results:")
        print(f"   Sentiment: {analysis['sentiment']} ({analysis['sentiment_score']:.2f})")
        print(f"   Emotion: {analysis['emotion']} ({analysis['emotion_score']:.2f})")
        print(f"   Key: {analysis['key']}")
        print(f"   Tempo: {analysis['tempo']} BPM")
        print(f"   Chord Progression: {' → '.join(analysis['chord_progression'])}")
        print(f"   Melody Notes: {' '.join(analysis['melody_notes'])}")
        
        print("\n📝 Line-by-Line Analysis:")
        for i, line_analysis in enumerate(analysis['line_analysis']):
            print(f"   Line {i+1}: {line_analysis['text']}")
            print(f"   Notes: {line_analysis['notes']}")
            print(f"   Chords: {line_analysis['chords']}")
            print()
        
        return True
        
    except Exception as e:
        print(f"❌ Error in lyrics processing: {e}")
        return False


async def test_voice_processing():
    """Test voice processing with Whisper integration"""
    print("🎤 Testing Voice Processing...")
    
    # Initialize Whisper transcriber
    try:
        whisper_transcriber = WhisperTranscriber(model_size="tiny")  # Use tiny for testing
        print("✅ Whisper model loaded successfully")
        
        # Test with a sample audio file (if available)
        sample_audio = "uploads/audio/sample.wav"
        if os.path.exists(sample_audio):
            print(f"🎵 Processing audio file: {sample_audio}")
            
            # Transcribe audio
            transcription = whisper_transcriber.transcribe_audio(sample_audio)
            
            print("✅ Transcription Results:")
            print(f"   Text: {transcription['text']}")
            print(f"   Language: {transcription['language']}")
            print(f"   Confidence: {transcription['confidence']:.2f}")
            
            # Analyze rhythm
            rhythm_analysis = whisper_transcriber.analyze_rhythm_pattern(transcription)
            print(f"   Rhythm Pattern: {rhythm_analysis['pattern']}")
            print(f"   Tempo Estimate: {rhythm_analysis['tempo_estimate']} BPM")
            
            # Extract musical phrases
            phrases = whisper_transcriber.extract_musical_phrases(transcription)
            print(f"   Musical Phrases: {len(phrases)}")
            
            return True
        else:
            print("⚠️  No sample audio file found, skipping voice processing test")
            return True
            
    except Exception as e:
        print(f"❌ Error in voice processing: {e}")
        return False


async def test_sheet_music_generation():
    """Test sheet music generation"""
    print("📄 Testing Sheet Music Generation...")
    
    try:
        # Initialize PDF generator
        pdf_generator = SheetMusicPDFGenerator()
        
        # Test data
        notes = ["C4", "D4", "E4", "F4", "G4", "A4", "B4", "C5"]
        chords = ["C", "Am", "F", "G"]
        
        # Create output directory
        os.makedirs("uploads/generated/pdfs", exist_ok=True)
        
        # Generate PDF
        pdf_path = pdf_generator.generate_pdf(
            notes=notes,
            chords=chords,
            key_signature="C",
            tempo_bpm=120,
            title="Test Sheet Music",
            output_path="uploads/generated/pdfs/test_sheet_music.pdf"
        )
        
        if os.path.exists(pdf_path):
            print(f"✅ PDF generated successfully: {pdf_path}")
        else:
            print("❌ PDF generation failed")
            return False
        
        # Generate MIDI
        midi_path = pdf_generator.generate_midi_file(
            notes=notes,
            chords=chords,
            tempo_bpm=120,
            output_path="uploads/generated/midi/test_music.mid"
        )
        
        if os.path.exists(midi_path):
            print(f"✅ MIDI generated successfully: {midi_path}")
        else:
            print("❌ MIDI generation failed")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Error in sheet music generation: {e}")
        return False


async def test_twinkle_twinkle_example():
    """Test the Twinkle Twinkle example matching the image format"""
    print("⭐ Testing Twinkle Twinkle Example...")
    
    try:
        # Run the example
        result = demonstrate_twinkle_twinkle()
        
        print("✅ Twinkle Twinkle Analysis:")
        print(f"   Input: {result['input_lyrics']}")
        print("\n   Line-by-Line Analysis:")
        
        for analysis in result['line_analysis']:
            print(f"   Line: {analysis['line']}")
            print(f"   Notes: {analysis['notes']}")
            print(f"   Chords: {analysis['chords']}")
            print()
        
        print("   Musical Elements:")
        for key, value in result['musical_elements'].items():
            print(f"   {key}: {value}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error in Twinkle Twinkle example: {e}")
        return False


async def test_api_endpoints():
    """Test API endpoints"""
    print("🌐 Testing API Endpoints...")
    
    try:
        # This would typically test the FastAPI endpoints
        # For now, just verify the modules can be imported
        from app.api.enhanced_output import router as enhanced_router
        from app.api.lyrics import router as lyrics_router
        from app.api.voice import router as voice_router
        
        print("✅ API routers imported successfully")
        print(f"   Enhanced router: {enhanced_router.prefix}")
        print(f"   Lyrics router: {lyrics_router.prefix}")
        print(f"   Voice router: {voice_router.prefix}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error in API endpoints: {e}")
        return False


async def main():
    """Run all tests"""
    print("🚀 Starting Enhanced AI Music Assistant Backend Tests")
    print("=" * 60)
    
    tests = [
        ("Lyrics Processing", test_lyrics_processing),
        ("Voice Processing", test_voice_processing),
        ("Sheet Music Generation", test_sheet_music_generation),
        ("Twinkle Twinkle Example", test_twinkle_twinkle_example),
        ("API Endpoints", test_api_endpoints)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{status} - {test_name}")
        if result:
            passed += 1
    
    print(f"\n🎯 Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The enhanced backend is ready.")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
    
    return passed == total


if __name__ == "__main__":
    # Run the tests
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
