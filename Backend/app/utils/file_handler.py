"""
File handling utilities for uploads and generated files
"""
import os
import uuid
from datetime import datetime, timedelta
from typing import Optional
from fastapi import UploadFile
from app.core.config import settings


async def save_uploaded_file(
    file: UploadFile, 
    session_id: str, 
    file_type: str
) -> str:
    """
    Save uploaded file to the appropriate directory
    """
    # Create directory if it doesn't exist
    upload_dir = os.path.join(settings.UPLOAD_DIR, file_type)
    os.makedirs(upload_dir, exist_ok=True)
    
    # Generate unique filename
    file_extension = os.path.splitext(file.filename)[1]
    unique_filename = f"{session_id}_{uuid.uuid4().hex}{file_extension}"
    file_path = os.path.join(upload_dir, unique_filename)
    
    # Save file
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    return file_path


def get_file_url(file_path: str) -> str:
    """
    Generate URL for accessing a file
    """
    # Extract relative path from uploads directory
    relative_path = os.path.relpath(file_path, settings.UPLOAD_DIR)
    return f"/api/files/{relative_path.replace(os.sep, '/')}"


def cleanup_old_files():
    """
    Clean up files older than retention period
    """
    current_time = datetime.utcnow()
    retention_days = settings.FILE_RETENTION_DAYS
    
    for root, dirs, files in os.walk(settings.UPLOAD_DIR):
        for file in files:
            file_path = os.path.join(root, file)
            file_time = datetime.fromtimestamp(os.path.getctime(file_path))
            
            if current_time - file_time > timedelta(days=retention_days):
                try:
                    os.remove(file_path)
                    print(f"Deleted old file: {file_path}")
                except OSError:
                    print(f"Could not delete file: {file_path}")


def get_file_size(file_path: str) -> int:
    """
    Get file size in bytes
    """
    return os.path.getsize(file_path)


def get_mime_type(file_path: str) -> str:
    """
    Get MIME type based on file extension
    """
    extension = os.path.splitext(file_path)[1].lower()
    
    mime_types = {
        '.wav': 'audio/wav',
        '.mp3': 'audio/mpeg',
        '.m4a': 'audio/mp4',
        '.flac': 'audio/flac',
        '.pdf': 'application/pdf',
        '.midi': 'audio/midi',
        '.mid': 'audio/midi',
        '.xml': 'application/xml',
        '.musicxml': 'application/vnd.recordare.musicxml+xml'
    }
    
    return mime_types.get(extension, 'application/octet-stream')
