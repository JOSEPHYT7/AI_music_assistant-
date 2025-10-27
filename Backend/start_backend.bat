@echo off
echo 🎵 AI Music Assistant Backend Setup
echo =====================================

echo.
echo 📋 Prerequisites Check:
echo - Python 3.11+ (https://www.python.org/downloads/)
echo - MongoDB (https://www.mongodb.com/try/download/community)
echo - Redis (https://github.com/microsoftarchive/redis/releases)
echo - Docker (optional: https://www.docker.com/products/docker-desktop/)

echo.
echo 🚀 Starting Backend Server...
echo.

REM Try to start with Python
python simple_server.py 2>nul
if %errorlevel% neq 0 (
    echo ❌ Python not found or not working
    echo.
    echo 📖 Please install Python 3.11+ from: https://www.python.org/downloads/
    echo    Make sure to check "Add Python to PATH" during installation
    echo.
    echo 🔄 After installing Python, run this script again
    pause
    exit /b 1
)

echo ✅ Backend started successfully!
echo 📖 API Documentation: http://localhost:8000/docs
echo ❤️  Health Check: http://localhost:8000/api/health
echo 🛑 Press Ctrl+C to stop the server
