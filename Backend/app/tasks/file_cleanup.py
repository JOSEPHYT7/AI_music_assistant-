"""
Celery task for file cleanup
"""
from celery import current_task
from app.core.celery_app import celery_app
from app.utils.file_handler import cleanup_old_files
from app.models.generated_file import GeneratedFile
from datetime import datetime, timedelta
import os


@celery_app.task
def cleanup_old_files_task():
    """
    Clean up old files and database records
    """
    try:
        # Clean up old files from filesystem
        cleanup_old_files()
        
        # Clean up old database records
        cutoff_date = datetime.utcnow() - timedelta(days=7)
        
        # Find old generated files
        old_files = await GeneratedFile.find(
            GeneratedFile.created_at < cutoff_date
        ).to_list()
        
        # Delete old files from filesystem and database
        for file_record in old_files:
            if os.path.exists(file_record.file_path):
                try:
                    os.remove(file_record.file_path)
                except OSError:
                    pass  # File might already be deleted
            
            # Delete database record
            await file_record.delete()
        
        return {
            'status': 'completed',
            'files_cleaned': len(old_files),
            'cutoff_date': cutoff_date.isoformat()
        }
        
    except Exception as e:
        return {
            'status': 'failed',
            'error': str(e)
        }


@celery_app.task
def periodic_cleanup():
    """
    Periodic cleanup task (runs daily)
    """
    return cleanup_old_files_task.delay()
