"""
Celery configuration for background task processing
"""
from celery import Celery
from app.core.config import settings

# Create Celery instance
celery_app = Celery(
    "ai_music_assistant",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=[
        "app.tasks.lyrics_processing",
        "app.tasks.voice_processing",
        "app.tasks.file_cleanup"
    ]
)

# Celery configuration
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,  # 5 minutes
    task_soft_time_limit=240,  # 4 minutes
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=50,
)
