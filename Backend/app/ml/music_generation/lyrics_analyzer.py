"""
Lyrics analysis and music generation from text
"""
import re
from typing import List, Dict, Tuple, Optional
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
import torch
from app.utils.music_utils import generate_chord_progression, analyze_musical_key, suggest_tempo


class LyricsAnalyzer:
    """Analyze lyrics and generate musical elements"""
    
    def __init__(self):
        # Initialize sentiment analysis model
        self.sentiment_pipeline = pipeline(
            "sentiment-analysis",
            model="cardiffnlp/twitter-roberta-base-sentiment-latest"
        )
        
        # Initialize emotion analysis
        self.emotion_pipeline = pipeline(
            "text-classification",
            model="j-hartmann/emotion-english-distilroberta-base"
        )
    
    def analyze_lyrics(self, lyrics: str) -> Dict:
        """
        Analyze lyrics for musical characteristics
        
        Returns:
            Dictionary with analysis results
        """
        # Clean lyrics
        cleaned_lyrics = self._clean_lyrics(lyrics)
        
        # Analyze sentiment
        sentiment_result = self.sentiment_pipeline(cleaned_lyrics)
        sentiment = sentiment_result[0]['label']
        sentiment_score = sentiment_result[0]['score']
        
        # Analyze emotion
        emotion_result = self.emotion_pipeline(cleaned_lyrics)
        emotion = emotion_result[0]['label']
        emotion_score = emotion_result[0]['score']
        
        # Extract musical characteristics
        characteristics = self._extract_musical_characteristics(cleaned_lyrics)
        
        # Determine key and tempo based on analysis
        key = self._determine_key(sentiment, emotion, characteristics)
        tempo = self._determine_tempo(sentiment, emotion, characteristics)
        
        # Generate chord progression
        chord_progression = generate_chord_progression(key, "basic")
        
        # Generate melody notes
        melody_notes = self._generate_melody_notes(cleaned_lyrics, key, tempo)
        
        return {
            'sentiment': sentiment,
            'sentiment_score': sentiment_score,
            'emotion': emotion,
            'emotion_score': emotion_score,
            'key': key,
            'tempo': tempo,
            'chord_progression': chord_progression,
            'melody_notes': melody_notes,
            'characteristics': characteristics
        }
    
    def _clean_lyrics(self, lyrics: str) -> str:
        """Clean and preprocess lyrics"""
        # Remove extra whitespace
        lyrics = re.sub(r'\s+', ' ', lyrics.strip())
        
        # Remove special characters but keep punctuation
        lyrics = re.sub(r'[^\w\s.,!?;:\'\"-]', '', lyrics)
        
        return lyrics
    
    def _extract_musical_characteristics(self, lyrics: str) -> Dict:
        """Extract musical characteristics from lyrics"""
        characteristics = {
            'rhyme_scheme': self._analyze_rhyme_scheme(lyrics),
            'syllable_count': self._count_syllables(lyrics),
            'line_length': self._analyze_line_length(lyrics),
            'repetition': self._analyze_repetition(lyrics),
            'rhythm_pattern': self._analyze_rhythm_pattern(lyrics)
        }
        
        return characteristics
    
    def _analyze_rhyme_scheme(self, lyrics: str) -> str:
        """Analyze rhyme scheme of lyrics"""
        lines = [line.strip() for line in lyrics.split('\n') if line.strip()]
        
        if len(lines) < 2:
            return "A"
        
        # Simple rhyme detection (last word of each line)
        rhyme_pattern = []
        for line in lines:
            words = line.split()
            if words:
                last_word = words[-1].lower().strip('.,!?;:"')
                # Extract last syllable (simplified)
                if len(last_word) >= 2:
                    rhyme = last_word[-2:]
                else:
                    rhyme = last_word
                rhyme_pattern.append(rhyme)
        
        # Create rhyme scheme
        rhyme_scheme = ""
        rhyme_map = {}
        rhyme_letter = ord('A')
        
        for rhyme in rhyme_pattern:
            if rhyme not in rhyme_map:
                rhyme_map[rhyme] = chr(rhyme_letter)
                rhyme_letter += 1
            rhyme_scheme += rhyme_map[rhyme]
        
        return rhyme_scheme
    
    def _count_syllables(self, lyrics: str) -> int:
        """Count total syllables in lyrics"""
        words = re.findall(r'\b\w+\b', lyrics.lower())
        total_syllables = 0
        
        for word in words:
            # Simple syllable counting (approximate)
            vowels = 'aeiouy'
            syllable_count = 0
            prev_was_vowel = False
            
            for char in word:
                is_vowel = char in vowels
                if is_vowel and not prev_was_vowel:
                    syllable_count += 1
                prev_was_vowel = is_vowel
            
            # Every word has at least one syllable
            if syllable_count == 0:
                syllable_count = 1
            
            total_syllables += syllable_count
        
        return total_syllables
    
    def _analyze_line_length(self, lyrics: str) -> Dict:
        """Analyze line length patterns"""
        lines = [line.strip() for line in lyrics.split('\n') if line.strip()]
        
        if not lines:
            return {'avg_length': 0, 'pattern': 'uniform'}
        
        line_lengths = [len(line.split()) for line in lines]
        avg_length = sum(line_lengths) / len(line_lengths)
        
        # Determine pattern
        if all(length == line_lengths[0] for length in line_lengths):
            pattern = 'uniform'
        elif len(set(line_lengths)) <= 2:
            pattern = 'alternating'
        else:
            pattern = 'varied'
        
        return {
            'avg_length': avg_length,
            'pattern': pattern,
            'lengths': line_lengths
        }
    
    def _analyze_repetition(self, lyrics: str) -> Dict:
        """Analyze repetition patterns"""
        lines = [line.strip().lower() for line in lyrics.split('\n') if line.strip()]
        
        if len(lines) < 2:
            return {'repetition_score': 0, 'repeated_lines': []}
        
        # Find repeated lines
        line_counts = {}
        for line in lines:
            line_counts[line] = line_counts.get(line, 0) + 1
        
        repeated_lines = [line for line, count in line_counts.items() if count > 1]
        repetition_score = len(repeated_lines) / len(set(lines))
        
        return {
            'repetition_score': repetition_score,
            'repeated_lines': repeated_lines
        }
    
    def _analyze_rhythm_pattern(self, lyrics: str) -> str:
        """Analyze rhythm pattern"""
        lines = [line.strip() for line in lyrics.split('\n') if line.strip()]
        
        if not lines:
            return 'unknown'
        
        # Analyze stress patterns (simplified)
        stress_patterns = []
        for line in lines:
            words = line.split()
            pattern = ""
            for word in words:
                # Simple stress pattern (stressed = 1, unstressed = 0)
                if len(word) > 3:
                    pattern += "10"  # Stressed-unstressed
                else:
                    pattern += "1"   # Stressed
            stress_patterns.append(pattern)
        
        # Determine overall pattern
        if all(pattern == stress_patterns[0] for pattern in stress_patterns):
            return 'regular'
        elif len(set(stress_patterns)) <= 2:
            return 'alternating'
        else:
            return 'irregular'
    
    def _determine_key(self, sentiment: str, emotion: str, characteristics: Dict) -> str:
        """Determine musical key based on analysis"""
        # Map sentiment and emotion to keys
        key_mapping = {
            ('POSITIVE', 'joy'): 'C',
            ('POSITIVE', 'love'): 'G',
            ('POSITIVE', 'optimism'): 'D',
            ('NEGATIVE', 'sadness'): 'Am',
            ('NEGATIVE', 'anger'): 'Em',
            ('NEGATIVE', 'fear'): 'F',
            ('NEUTRAL', 'neutral'): 'C'
        }
        
        # Get base key
        base_key = key_mapping.get((sentiment, emotion), 'C')
        
        # Adjust based on characteristics
        if characteristics['rhythm_pattern'] == 'irregular':
            # Use minor keys for irregular rhythm
            if base_key in ['C', 'G', 'D']:
                base_key = base_key.lower() + 'm'
        
        return base_key
    
    def _determine_tempo(self, sentiment: str, emotion: str, characteristics: Dict) -> int:
        """Determine tempo based on analysis"""
        base_tempo = 120
        
        # Adjust based on sentiment
        if sentiment == 'POSITIVE':
            base_tempo += 20
        elif sentiment == 'NEGATIVE':
            base_tempo -= 20
        
        # Adjust based on emotion
        emotion_tempo_adjustments = {
            'joy': 30,
            'love': 10,
            'optimism': 20,
            'sadness': -30,
            'anger': 40,
            'fear': -10,
            'neutral': 0
        }
        
        base_tempo += emotion_tempo_adjustments.get(emotion, 0)
        
        # Adjust based on rhythm pattern
        if characteristics['rhythm_pattern'] == 'regular':
            base_tempo += 10
        elif characteristics['rhythm_pattern'] == 'irregular':
            base_tempo -= 10
        
        return max(60, min(180, base_tempo))  # Clamp between 60-180 BPM
    
    def _generate_melody_notes(self, lyrics: str, key: str, tempo: int) -> List[str]:
        """Generate melody notes based on lyrics analysis - matching the format from the image"""
        lines = [line.strip() for line in lyrics.split('\n') if line.strip()]
        
        if not lines:
            return []
        
        # Enhanced scale for the key with more notes for better melody
        scales = {
            'C': ['C4', 'D4', 'E4', 'F4', 'G4', 'A4', 'B4', 'C5', 'D5', 'E5'],
            'G': ['G4', 'A4', 'B4', 'C5', 'D5', 'E5', 'F#5', 'G5', 'A5', 'B5'],
            'D': ['D4', 'E4', 'F#4', 'G4', 'A4', 'B4', 'C#5', 'D5', 'E5', 'F#5'],
            'Am': ['A4', 'B4', 'C5', 'D5', 'E5', 'F5', 'G5', 'A5', 'B5', 'C6'],
            'Em': ['E4', 'F#4', 'G4', 'A4', 'B4', 'C5', 'D5', 'E5', 'F#5', 'G5'],
            'F': ['F4', 'G4', 'A4', 'Bb4', 'C5', 'D5', 'E5', 'F5', 'G5', 'A5']
        }
        
        scale = scales.get(key, scales['C'])
        
        # Generate notes based on line length and rhythm - matching the image format
        melody_notes = []
        for line in lines:
            words = line.split()
            line_notes = []
            
            # Create a more musical pattern for each line
            for i, word in enumerate(words):
                # Create a melodic pattern that follows the rhythm
                if len(words) == 1:  # Single word
                    note = scale[0]  # Root note
                elif len(words) == 2:  # Two words
                    if i == 0:
                        note = scale[0]  # Root
                    else:
                        note = scale[2]  # Third
                elif len(words) == 3:  # Three words
                    if i == 0:
                        note = scale[0]  # Root
                    elif i == 1:
                        note = scale[2]  # Third
                    else:
                        note = scale[4]  # Fifth
                else:  # Four or more words
                    if i == 0:
                        note = scale[0]  # Root
                    elif i == 1:
                        note = scale[2]  # Third
                    elif i == 2:
                        note = scale[4]  # Fifth
                    else:
                        note = scale[6]  # Seventh
                
                line_notes.append(note)
            
            melody_notes.extend(line_notes)
        
        return melody_notes
    
    def generate_enhanced_analysis(self, lyrics: str) -> Dict:
        """
        Generate enhanced analysis matching the image format
        """
        # Clean lyrics
        cleaned_lyrics = self._clean_lyrics(lyrics)
        lines = [line.strip() for line in cleaned_lyrics.split('\n') if line.strip()]
        
        # Analyze sentiment and emotion
        sentiment_result = self.sentiment_pipeline(cleaned_lyrics)
        sentiment = sentiment_result[0]['label']
        sentiment_score = sentiment_result[0]['score']
        
        emotion_result = self.emotion_pipeline(cleaned_lyrics)
        emotion = emotion_result[0]['label']
        emotion_score = emotion_result[0]['score']
        
        # Extract musical characteristics
        characteristics = self._extract_musical_characteristics(cleaned_lyrics)
        
        # Determine key and tempo
        key = self._determine_key(sentiment, emotion, characteristics)
        tempo = self._determine_tempo(sentiment, emotion, characteristics)
        
        # Generate chord progression
        chord_progression = generate_chord_progression(key, "basic")
        
        # Generate melody notes for each line
        melody_notes = self._generate_melody_notes(cleaned_lyrics, key, tempo)
        
        # Create line-by-line analysis matching the image format
        line_analysis = []
        current_note_index = 0
        
        for line in lines:
            words = line.split()
            line_notes = []
            
            # Generate notes for this line
            for word in words:
                if current_note_index < len(melody_notes):
                    line_notes.append(melody_notes[current_note_index])
                    current_note_index += 1
            
            # Generate chords for this line (simplified)
            line_chords = chord_progression[:min(2, len(chord_progression))]
            
            line_analysis.append({
                "text": line,
                "notes": " ".join(line_notes),
                "chords": " → ".join(line_chords)
            })
        
        return {
            'sentiment': sentiment,
            'sentiment_score': sentiment_score,
            'emotion': emotion,
            'emotion_score': emotion_score,
            'key': key,
            'tempo': tempo,
            'chord_progression': chord_progression,
            'melody_notes': melody_notes,
            'line_analysis': line_analysis,
            'characteristics': characteristics
        }
