"""
PDF generation for sheet music
"""
import os
from typing import List, Dict, Optional
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from music21 import stream, note, chord, meter, tempo, key
from app.utils.music_utils import create_music_stream, generate_midi_file


class SheetMusicPDFGenerator:
    """Generate PDF sheet music from notes and chords"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        self.styles.add(ParagraphStyle(
            name='Title',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        ))
        
        self.styles.add(ParagraphStyle(
            name='Subtitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=20,
            alignment=TA_CENTER,
            textColor=colors.darkgreen
        ))
        
        self.styles.add(ParagraphStyle(
            name='MusicInfo',
            parent=self.styles['Normal'],
            fontSize=12,
            spaceAfter=10,
            alignment=TA_LEFT
        ))
    
    def generate_pdf(
        self, 
        notes: List[str], 
        chords: List[str], 
        key_signature: str = "C",
        tempo_bpm: int = 120,
        title: str = "Generated Music",
        output_path: str = None
    ) -> str:
        """
        Generate PDF sheet music
        
        Args:
            notes: List of musical notes
            chords: List of chord progressions
            key_signature: Musical key
            tempo_bpm: Tempo in BPM
            title: Title for the sheet music
            output_path: Output file path
            
        Returns:
            Path to generated PDF file
        """
        if output_path is None:
            output_path = f"generated_sheet_music_{hash(''.join(notes))}.pdf"
        
        # Create PDF document
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18
        )
        
        # Build content
        story = []
        
        # Title
        story.append(Paragraph(title, self.styles['Title']))
        story.append(Spacer(1, 12))
        
        # Music information
        music_info = [
            f"Key: {key_signature}",
            f"Tempo: {tempo_bpm} BPM",
            f"Time Signature: 4/4"
        ]
        
        for info in music_info:
            story.append(Paragraph(info, self.styles['MusicInfo']))
        
        story.append(Spacer(1, 20))
        
        # Notes section
        story.append(Paragraph("Musical Notes", self.styles['Subtitle']))
        story.append(Spacer(1, 12))
        
        # Format notes for display
        notes_text = " ".join(notes)
        story.append(Paragraph(f"<b>Notes:</b> {notes_text}", self.styles['Normal']))
        story.append(Spacer(1, 12))
        
        # Chord progression section
        story.append(Paragraph("Chord Progression", self.styles['Subtitle']))
        story.append(Spacer(1, 12))
        
        # Format chords for display
        chords_text = " - ".join(chords)
        story.append(Paragraph(f"<b>Chords:</b> {chords_text}", self.styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Create a simple table for better formatting
        data = [
            ['Musical Elements', 'Values'],
            ['Notes', notes_text],
            ['Chords', chords_text],
            ['Key', key_signature],
            ['Tempo', f"{tempo_bpm} BPM"],
            ['Time Signature', '4/4']
        ]
        
        table = Table(data, colWidths=[2*inch, 4*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(table)
        story.append(Spacer(1, 20))
        
        # Add instructions
        instructions = [
            "Instructions:",
            "1. Use the notes above to play the melody",
            "2. Use the chord progression for accompaniment",
            "3. Adjust tempo as needed for your performance",
            "4. Feel free to add your own musical interpretation"
        ]
        
        for instruction in instructions:
            story.append(Paragraph(instruction, self.styles['Normal']))
        
        # Build PDF
        doc.build(story)
        
        return output_path
    
    def generate_midi_file(
        self, 
        notes: List[str], 
        chords: List[str], 
        tempo_bpm: int = 120,
        output_path: str = None
    ) -> str:
        """
        Generate MIDI file from notes and chords
        
        Args:
            notes: List of musical notes
            chords: List of chord progressions
            tempo_bpm: Tempo in BPM
            output_path: Output file path
            
        Returns:
            Path to generated MIDI file
        """
        if output_path is None:
            output_path = f"generated_music_{hash(''.join(notes))}.mid"
        
        # Generate MIDI using music21
        midi = generate_midi_file(notes, chords, tempo_bpm)
        midi.write(output_path)
        
        return output_path
    
    def generate_musicxml(
        self, 
        notes: List[str], 
        chords: List[str], 
        key_signature: str = "C",
        tempo_bpm: int = 120,
        output_path: str = None
    ) -> str:
        """
        Generate MusicXML file from notes and chords
        
        Args:
            notes: List of musical notes
            chords: List of chord progressions
            key_signature: Musical key
            tempo_bpm: Tempo in BPM
            output_path: Output file path
            
        Returns:
            Path to generated MusicXML file
        """
        if output_path is None:
            output_path = f"generated_music_{hash(''.join(notes))}.musicxml"
        
        # Create music stream
        music_stream = create_music_stream(notes, chords, tempo_bpm)
        
        # Write MusicXML
        music_stream.write('musicxml', fp=output_path)
        
        return output_path
