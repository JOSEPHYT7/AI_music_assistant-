#!/usr/bin/env python3
"""
Startup script for AI Music Assistant Backend
"""
import os
import sys
import subprocess
from pathlib import Path

def check_requirements():
    """Check if required services are running"""
    print("🔍 Checking system requirements...")
    
    # Check Python version
    if sys.version_info < (3, 11):
        print("❌ Python 3.11+ required")
        return False
    
    print("✅ Python version OK")
    return True

def install_dependencies():
    """Install Python dependencies"""
    print("📦 Installing dependencies...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
        print("✅ Dependencies installed")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        return False

def create_directories():
    """Create necessary directories"""
    print("📁 Creating directories...")
    directories = [
        "uploads",
        "uploads/audio",
        "uploads/generated",
        "uploads/generated/pdfs",
        "uploads/generated/midi",
        "uploads/generated/musicxml",
        "models"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
    
    print("✅ Directories created")
    return True

def start_application():
    """Start the FastAPI application"""
    print("🚀 Starting AI Music Assistant Backend...")
    try:
        subprocess.run([
            sys.executable, "-m", "uvicorn", 
            "app.main:app", 
            "--host", "0.0.0.0", 
            "--port", "8000",
            "--reload"
        ])
    except KeyboardInterrupt:
        print("\n👋 Shutting down...")
    except Exception as e:
        print(f"❌ Error starting application: {e}")

def main():
    """Main startup function"""
    print("🎵 AI Music Assistant Backend")
    print("=" * 40)
    
    if not check_requirements():
        sys.exit(1)
    
    if not install_dependencies():
        sys.exit(1)
    
    if not create_directories():
        sys.exit(1)
    
    print("\n🎯 Starting application...")
    print("📖 API Documentation: http://localhost:8000/docs")
    print("❤️  Health Check: http://localhost:8000/api/health")
    print("🛑 Press Ctrl+C to stop")
    print("=" * 40)
    
    start_application()

if __name__ == "__main__":
    main()
