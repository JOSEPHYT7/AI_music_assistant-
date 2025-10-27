# AI Music Assistant Backend - Setup Instructions

## Prerequisites

Before starting the backend, you need to install the following:

### 1. Python 3.11+
Download and install Python from: https://www.python.org/downloads/
- Make sure to check "Add Python to PATH" during installation
- Verify installation: `python --version` or `py --version`

### 2. MongoDB
Download and install MongoDB Community Server from: https://www.mongodb.com/try/download/community
- Or use MongoDB Atlas (cloud): https://www.mongodb.com/atlas

### 3. Redis
Download Redis for Windows from: https://github.com/microsoftarchive/redis/releases
- Or use Redis on Docker if you have Docker installed

### 4. Docker (Optional but Recommended)
Download Docker Desktop from: https://www.docker.com/products/docker-desktop/

## Installation Methods

### Method 1: Direct Python Installation

1. **Install Python dependencies:**
   ```bash
   cd Backend
   pip install -r requirements.txt
   ```

2. **Start MongoDB and Redis:**
   - Start MongoDB service
   - Start Redis server

3. **Run the application:**
   ```bash
   python start.py
   # OR
   uvicorn app.main:app --reload
   ```

### Method 2: Docker Compose (Recommended)

1. **Install Docker Desktop**

2. **Start all services:**
   ```bash
   cd Backend
   docker-compose up -d
   ```

3. **View logs:**
   ```bash
   docker-compose logs -f backend
   ```

## Quick Start (If you have Python installed)

```bash
# Navigate to backend directory
cd Backend

# Install dependencies
pip install fastapi uvicorn motor beanie pymongo redis celery

# Start MongoDB and Redis (you need to install these first)
# Then run:
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Testing the API

Once the backend is running:

1. **API Documentation:** http://localhost:8000/docs
2. **Health Check:** http://localhost:8000/api/health
3. **Test endpoints:**
   - POST http://localhost:8000/api/generateFromLyrics
   - POST http://localhost:8000/api/generateFromVoice

## Troubleshooting

### Python not found
- Install Python from python.org
- Make sure Python is added to PATH
- Try using `py` instead of `python`

### MongoDB connection error
- Make sure MongoDB is running
- Check connection string in .env file
- Default: `mongodb://localhost:27017/ai_music_assistant`

### Redis connection error
- Make sure Redis is running
- Check Redis URL in .env file
- Default: `redis://localhost:6379`

### Port already in use
- Change port in .env file or docker-compose.yml
- Kill process using port 8000: `netstat -ano | findstr :8000`

## Production Deployment

For production deployment, use Docker Compose:

```bash
# Build and start all services
docker-compose up -d

# Scale services if needed
docker-compose up -d --scale celery_worker=3

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## Environment Variables

Create a `.env` file in the Backend directory:

```env
# Database
MONGODB_URL=mongodb://localhost:27017/ai_music_assistant
REDIS_URL=redis://localhost:6379

# Application
DEBUG=True
HOST=0.0.0.0
PORT=8000

# File Storage
UPLOAD_DIR=./uploads
MAX_FILE_SIZE=10485760

# Security
SECRET_KEY=your-secret-key-change-in-production
```

## Next Steps

1. Install the prerequisites above
2. Follow one of the installation methods
3. Test the API endpoints
4. Connect your frontend to the backend
5. Deploy to production using Docker Compose
