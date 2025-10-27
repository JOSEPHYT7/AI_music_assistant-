# AI Music Assistant Backend

A sophisticated FastAPI backend for generating musical notes, chords, and sheet music from lyrics and voice recordings using advanced AI/ML techniques.

## 🚀 Features

- **Lyrics Processing**: Analyze lyrics and generate musical accompaniment
- **Voice Processing**: Convert voice recordings to musical notation
- **AI/ML Integration**: Advanced pitch detection, music theory analysis
- **Sheet Music Generation**: PDF, MIDI, and MusicXML output
- **Background Processing**: Celery for heavy AI workloads
- **Scalable Architecture**: MongoDB, Redis, Docker support

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| **Backend Framework** | FastAPI (Python) | High-performance async API |
| **Database** | MongoDB (with Motor) | Flexible document storage |
| **AI/ML Processing** | librosa, music21, transformers | Audio analysis & music generation |
| **Task Queue** | Celery + Redis | Background processing |
| **Cache Layer** | Redis | Session & result caching |
| **File Storage** | Local/S3 | Audio & generated files |
| **PDF Generation** | music21 + reportlab | Sheet music creation |
| **Containerization** | Docker + Docker Compose | Easy deployment |

## 📁 Project Structure

```
Backend/
├── app/
│   ├── api/                    # API routes
│   │   ├── lyrics.py          # Lyrics processing endpoints
│   │   ├── voice.py           # Voice processing endpoints
│   │   └── health.py          # Health check endpoints
│   ├── core/                  # Core configuration
│   │   ├── config.py          # Settings & environment
│   │   ├── database.py        # MongoDB connection
│   │   └── celery_app.py      # Celery configuration
│   ├── models/               # Database models
│   │   ├── session.py        # Session tracking
│   │   ├── lyrics_result.py  # Lyrics processing results
│   │   ├── voice_result.py   # Voice processing results
│   │   └── generated_file.py # Generated files tracking
│   ├── ml/                   # Machine Learning services
│   │   ├── audio_processing/ # Audio analysis
│   │   │   └── pitch_detection.py
│   │   ├── music_generation/ # Music generation
│   │   │   └── lyrics_analyzer.py
│   │   └── sheet_music/     # Sheet music generation
│   │       └── pdf_generator.py
│   ├── tasks/               # Celery background tasks
│   │   ├── lyrics_processing.py
│   │   ├── voice_processing.py
│   │   └── file_cleanup.py
│   ├── utils/               # Utility functions
│   │   ├── file_handler.py  # File management
│   │   ├── audio_utils.py   # Audio processing
│   │   └── music_utils.py   # Music theory utilities
│   └── main.py             # FastAPI application
├── uploads/                 # File storage
│   ├── audio/              # Uploaded audio files
│   └── generated/          # Generated files
│       ├── pdfs/           # PDF sheet music
│       ├── midi/            # MIDI files
│       └── musicxml/        # MusicXML files
├── tests/                  # Test files
├── requirements.txt         # Python dependencies
├── Dockerfile              # Docker configuration
├── docker-compose.yml      # Multi-service setup
└── README.md              # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- MongoDB
- Redis
- Docker & Docker Compose (optional)

### Installation

1. **Clone and setup**:
   ```bash
   cd Backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Environment setup**:
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

3. **Start services**:
   ```bash
   # Start MongoDB and Redis
   # Then start the application
   uvicorn app.main:app --reload
   ```

### Docker Setup

```bash
# Start all services with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f backend

# Stop services
docker-compose down
```

## 📡 API Endpoints

### Core Endpoints

- `POST /api/generateFromLyrics` - Process lyrics
- `POST /api/generateFromVoice` - Process voice recording
- `GET /api/lyrics/{session_id}` - Get lyrics result
- `GET /api/voice/{session_id}` - Get voice result
- `GET /api/health` - Health check
- `GET /api/status` - System status

### File Serving

- `GET /api/files/{path}` - Serve generated files

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `MONGODB_URL` | MongoDB connection string | `mongodb://localhost:27017/ai_music_assistant` |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379` |
| `UPLOAD_DIR` | File upload directory | `./uploads` |
| `MAX_FILE_SIZE` | Maximum file size (bytes) | `10485760` (10MB) |
| `DEBUG` | Debug mode | `False` |

### AI/ML Models

The system uses several AI/ML libraries:

- **librosa**: Audio analysis and pitch detection
- **music21**: Music theory and notation
- **transformers**: Text analysis for lyrics
- **pretty_midi**: MIDI file generation

## 🧪 Testing

```bash
# Run tests
pytest tests/

# Run with coverage
pytest --cov=app tests/
```

## 📊 Monitoring

- **API Documentation**: http://localhost:8000/docs
- **Celery Monitoring**: http://localhost:5555 (Flower)
- **Health Check**: http://localhost:8000/api/health

## 🔄 Background Processing

The system uses Celery for background processing:

- **Lyrics Processing**: Sentiment analysis, music generation
- **Voice Processing**: Pitch detection, note extraction
- **File Cleanup**: Automatic cleanup of old files

## 📈 Performance

- **Async Processing**: FastAPI for high concurrency
- **Background Tasks**: Celery for heavy AI workloads
- **Caching**: Redis for session and result caching
- **File Management**: Efficient file storage and cleanup

## 🛡️ Security

- **File Validation**: Audio format and size validation
- **Session Management**: Secure session tracking
- **Error Handling**: Comprehensive error management
- **Input Sanitization**: Safe input processing

## 🚀 Deployment

### Production Deployment

1. **Environment Setup**:
   ```bash
   export MONGODB_URL="mongodb://your-mongodb-url"
   export REDIS_URL="redis://your-redis-url"
   export SECRET_KEY="your-secret-key"
   ```

2. **Start Services**:
   ```bash
   # Start with Gunicorn
   gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
   
   # Start Celery worker
   celery -A app.core.celery_app worker --loglevel=info
   ```

### Docker Production

```bash
# Build and deploy
docker-compose -f docker-compose.prod.yml up -d
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For support and questions:

- Create an issue on GitHub
- Check the documentation at `/docs`
- Review the health endpoint at `/api/health`
