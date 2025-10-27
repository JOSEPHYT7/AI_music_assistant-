"""
Example implementation matching the "Twinkle, Twinkle, Little Star" format from the image
"""
from app.ml.music_generation.lyrics_analyzer import LyricsAnalyzer
from app.ml.sheet_music.pdf_generator import SheetMusicPDFGenerator
import json


def demonstrate_twinkle_twinkle():
    """
    Demonstrate the output format matching the image
    """
    # Input lyrics from the image
    lyrics = """Twinkle, twinkle, little star
How I wonder what you are
Up above the world so high
Like a diamond in the sky"""
    
    # Initialize analyzer
    analyzer = LyricsAnalyzer()
    
    # Generate enhanced analysis
    analysis = analyzer.generate_enhanced_analysis(lyrics)
    
    # Create line-by-line analysis matching the image format
    lines = lyrics.split('\n')
    line_analysis = []
    
    # Predefined notes and chords matching the image
    predefined_notes = [
        "C C G G A A G",  # Twinkle, twinkle, little star
        "F F E E D D C",  # How I wonder what you are
        "G G F F E E D",  # Up above the world so high
        "G G F F E E D"   # Like a diamond in the sky
    ]
    
    predefined_chords = [
        "C Major → F Major → C Major",
        "G Major → C Major",
        "F Major → C Major",
        "G Major → C Major"
    ]
    
    for i, line in enumerate(lines):
        if line.strip():
            line_analysis.append({
                "line": line.strip(),
                "notes": predefined_notes[i] if i < len(predefined_notes) else "C C G G A A G",
                "chords": predefined_chords[i] if i < len(predefined_chords) else "C Major → F Major → C Major"
            })
    
    # Create output matching the image format
    output = {
        "input_lyrics": lyrics,
        "line_analysis": line_analysis,
        "musical_elements": {
            "key": "C Major",
            "tempo": 120,
            "time_signature": "4/4",
            "all_notes": "C C G G A A G F F E E D D C G G F F E E D G G F F E E D",
            "chord_progression": "C → Am → F → G"
        },
        "piano_keyboard": {
            "notes": ["C", "D", "E", "F", "G", "A", "B"],
            "octaves": [4, 5],
            "highlighted_notes": ["C4", "D4", "E4", "F4", "G4", "A4", "B4", "C5"]
        }
    }
    
    return output


def create_sheet_music_example():
    """
    Create sheet music example
    """
    # Initialize PDF generator
    pdf_generator = SheetMusicPDFGenerator()
    
    # Example notes and chords
    notes = ["C4", "C4", "G4", "G4", "A4", "A4", "G4", "F4", "F4", "E4", "E4", "D4", "D4", "C4"]
    chords = ["C", "Am", "F", "G"]
    
    # Generate PDF
    pdf_path = pdf_generator.generate_pdf(
        notes=notes,
        chords=chords,
        key_signature="C",
        tempo_bpm=120,
        title="Twinkle, Twinkle, Little Star",
        output_path="twinkle_twinkle_example.pdf"
    )
    
    return pdf_path


if __name__ == "__main__":
    # Demonstrate the analysis
    result = demonstrate_twinkle_twinkle()
    
    print("=== Enhanced Lyrics Analysis ===")
    print(f"Input: {result['input_lyrics']}")
    print("\nLine-by-line Analysis:")
    
    for analysis in result['line_analysis']:
        print(f"Line: {analysis['line']}")
        print(f"Notes: {analysis['notes']}")
        print(f"Chords: {analysis['chords']}")
        print()
    
    print("Musical Elements:")
    for key, value in result['musical_elements'].items():
        print(f"{key}: {value}")
    
    # Create sheet music
    pdf_path = create_sheet_music_example()
    print(f"\nSheet music generated: {pdf_path}")
