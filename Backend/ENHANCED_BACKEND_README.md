# Enhanced AI Music Assistant Backend

This enhanced backend implements the complete tech stack shown in the presentation images, providing advanced music analysis and generation capabilities.

## 🎵 Tech Stack Implementation

### Backend Architecture
- **FastAPI**: Modern, fast web framework for building APIs
- **Python**: Core programming language
- **MongoDB**: Document database for storing results
- **Celery**: Distributed task queue for background processing
- **Redis**: In-memory data structure store for caching

### AI/ML Components
- **PyTorch**: Deep learning framework
- **Transformers**: Hugging Face transformers for NLP
- **Whisper ASR**: OpenAI's automatic speech recognition
- **Librosa**: Audio and music analysis
- **Music21**: Computer-aided musicology toolkit

### Audio/Music Processing
- **Torchaudio**: PyTorch's audio domain library
- **PrettyMIDI**: MIDI file manipulation
- **Mido**: MIDI I/O library
- **Soundfile**: Audio file I/O

### Visualization & Export
- **VexFlow**: JavaScript music notation rendering
- **ReportLab**: PDF generation
- **MusicXML**: Standard music notation format

## 🚀 Features

### 1. Enhanced Lyrics Processing
- **Sentiment Analysis**: Analyzes emotional content of lyrics
- **Emotion Detection**: Identifies specific emotions (joy, sadness, love, etc.)
- **Musical Key Detection**: Determines appropriate musical key
- **Tempo Analysis**: Suggests appropriate tempo based on content
- **Chord Progression Generation**: Creates harmonically appropriate chord progressions
- **Line-by-Line Analysis**: Provides detailed analysis for each line of lyrics

### 2. Advanced Voice Processing
- **Whisper ASR Integration**: High-quality speech-to-text transcription
- **Pitch Detection**: Advanced pitch detection using multiple algorithms
- **Note Extraction**: Converts audio to musical notes with timing
- **Chord Detection**: Identifies chord progressions from audio
- **Rhythm Analysis**: Analyzes rhythm patterns and tempo
- **Musical Phrase Extraction**: Identifies musical phrases in speech

### 3. Sheet Music Generation
- **PDF Export**: Generates professional sheet music in PDF format
- **MIDI Generation**: Creates MIDI files for playback
- **MusicXML Export**: Standard format for music software
- **Piano Keyboard Visualization**: Interactive keyboard display
- **Chord Charts**: Visual chord progression representation

## 📁 Project Structure

```
Backend/
├── app/
│   ├── api/
│   │   ├── enhanced_output.py      # Enhanced API endpoints
│   │   ├── lyrics.py               # Lyrics processing API
│   │   ├── voice.py                # Voice processing API
│   │   └── health.py               # Health check API
│   ├── ml/
│   │   ├── audio_processing/
│   │   │   ├── pitch_detection.py  # Pitch detection algorithms
│   │   │   └── whisper_transcription.py  # Whisper ASR integration
│   │   ├── music_generation/
│   │   │   └── lyrics_analyzer.py  # Enhanced lyrics analysis
│   │   └── sheet_music/
│   │       └── pdf_generator.py    # Sheet music generation
│   ├── models/                     # Database models
│   ├── tasks/                      # Celery background tasks
│   └── utils/                      # Utility functions
├── examples/
│   └── twinkle_twinkle_example.py  # Example implementation
└── test_enhanced_backend.py       # Comprehensive test suite
```

## 🛠️ Installation

### Prerequisites
- Python 3.8+
- MongoDB
- Redis
- FFmpeg (for audio processing)

### Setup
1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd AI\ Music\ Assistan/Backend
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

4. **Start services**
   ```bash
   # Start MongoDB and Redis
   # Then start the backend
   python app/main.py
   ```

## 🧪 Testing

Run the comprehensive test suite:

```bash
python test_enhanced_backend.py
```

This will test:
- Lyrics processing with enhanced analysis
- Voice processing with Whisper integration
- Sheet music generation
- API endpoints
- Example implementations

## 📚 API Documentation

### Enhanced Endpoints

#### Lyrics Processing
```http
POST /api/generateFromLyrics
Content-Type: application/json

{
  "lyrics": "Twinkle, twinkle, little star\nHow I wonder what you are"
}
```

#### Voice Processing
```http
POST /api/generateFromVoice
Content-Type: multipart/form-data

# Upload audio file (WAV, MP3, M4A, FLAC)
```

#### Enhanced Results
```http
GET /api/enhanced/lyrics/{session_id}
GET /api/enhanced/voice/{session_id}
```

### Response Format

The enhanced API provides detailed responses matching the presentation format:

```json
{
  "session_id": "uuid",
  "status": "completed",
  "input_lyrics": "Twinkle, twinkle, little star...",
  "line_analysis": [
    {
      "line": "Twinkle, twinkle, little star",
      "notes": "C C G G A A G",
      "chords": "C Major → F Major → C Major"
    }
  ],
  "musical_elements": {
    "key": "C Major",
    "tempo": 120,
    "chord_progression": "C → Am → F → G"
  },
  "generated_files": [
    {
      "type": "pdf",
      "name": "sheet_music.pdf",
      "description": "Sheet music in PDF format"
    }
  ]
}
```

## 🎼 Example Usage

### Twinkle Twinkle Little Star
The system can process the classic nursery rhyme and generate:

- **Musical Notes**: C C G G A A G, F F E E D D C, etc.
- **Chord Progressions**: C Major → F Major → C Major
- **Sheet Music**: Professional PDF with notation
- **MIDI File**: For playback and further editing
- **Piano Keyboard**: Visual representation of notes

### Voice Input Processing
Upload a humming or singing recording to get:

- **Transcription**: Text of what was sung
- **Musical Notes**: Extracted from the audio
- **Chord Analysis**: Detected chord progressions
- **Rhythm Analysis**: Tempo and pattern detection
- **Sheet Music**: Generated from the analysis

## 🔧 Configuration

### Whisper Model Selection
```python
# In whisper_transcription.py
whisper_transcriber = WhisperTranscriber(model_size="base")
# Options: tiny, base, small, medium, large
```

### Audio Processing Settings
```python
# In pitch_detection.py
pitch_detector = PitchDetector(sr=22050)  # Sample rate
```

## 🚀 Deployment

### Docker Deployment
```bash
docker-compose up -d
```

### Production Setup
1. Configure MongoDB and Redis
2. Set up SSL certificates
3. Configure reverse proxy (nginx)
4. Set up monitoring and logging

## 📊 Performance

- **Lyrics Processing**: ~2-3 seconds for typical songs
- **Voice Processing**: ~5-10 seconds depending on audio length
- **Sheet Music Generation**: ~1-2 seconds
- **Whisper Transcription**: ~2-5 seconds per minute of audio

## 🔍 Monitoring

The system includes comprehensive logging and monitoring:

- **Task Progress**: Real-time updates via Celery
- **Error Handling**: Detailed error messages and recovery
- **Performance Metrics**: Processing times and success rates
- **File Management**: Automatic cleanup of temporary files

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the documentation
- Review the test examples

---

**Note**: This enhanced backend implements the complete tech stack shown in the presentation images, providing professional-grade music analysis and generation capabilities.
