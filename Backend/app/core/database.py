"""
Database configuration and connection management
"""
from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
from app.models.session import Session
from app.models.lyrics_result import LyricsResult
from app.models.voice_result import VoiceResult
from app.models.generated_file import GeneratedFile
from app.core.config import settings


class Database:
    """Database connection manager"""
    
    client: AsyncIOMotorClient = None
    database = None


db = Database()


async def connect_to_mongo():
    """Create database connection"""
    db.client = AsyncIOMotorClient(settings.MONGODB_URL)
    db.database = db.client[settings.DATABASE_NAME]
    
    # Initialize Beanie with the models
    await init_beanie(
        database=db.database,
        document_models=[
            Session,
            LyricsResult,
            VoiceResult,
            GeneratedFile
        ]
    )
    print("Connected to MongoDB")


async def close_mongo_connection():
    """Close database connection"""
    if db.client:
        db.client.close()
        print("Disconnected from MongoDB")
