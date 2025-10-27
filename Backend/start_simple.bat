@echo off
echo 🎵 AI Music Assistant Backend - Simple Start
echo ============================================

echo.
echo 📋 This will start a simplified backend server for testing
echo.

REM Try to start the simplified server
echo 🚀 Starting simplified server...
python simple_server.py

if %errorlevel% neq 0 (
    echo.
    echo ❌ Failed to start server
    echo.
    echo 📖 Possible solutions:
    echo 1. Install Python 3.11+ from: https://www.python.org/downloads/
    echo 2. Make sure Python is added to PATH
    echo 3. Install dependencies: pip install fastapi uvicorn python-multipart pydantic
    echo.
    pause
    exit /b 1
)

echo.
echo ✅ Server started successfully!
echo 📖 API Documentation: http://localhost:8000/docs
echo ❤️  Health Check: http://localhost:8000/api/health
echo 🛑 Press Ctrl+C to stop the server
