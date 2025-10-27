"""
Main FastAPI application for AI Music Assistant Backend
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

from app.core.config import settings
from app.core.database import connect_to_mongo, close_mongo_connection
from app.api import lyrics, voice, health, enhanced_output

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI Music Assistant Backend - Generate musical notes and sheet music from lyrics and voice",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # Frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(lyrics.router)
app.include_router(voice.router)
app.include_router(health.router)
app.include_router(enhanced_output.router)

# Mount static files
if os.path.exists(settings.UPLOAD_DIR):
    app.mount("/api/files", StaticFiles(directory=settings.UPLOAD_DIR), name="files")


@app.on_event("startup")
async def startup_event():
    """Application startup event"""
    # Connect to MongoDB
    await connect_to_mongo()
    
    # Create upload directories
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    os.makedirs(os.path.join(settings.UPLOAD_DIR, "audio"), exist_ok=True)
    os.makedirs(os.path.join(settings.UPLOAD_DIR, "generated"), exist_ok=True)
    os.makedirs(os.path.join(settings.UPLOAD_DIR, "generated", "pdfs"), exist_ok=True)
    os.makedirs(os.path.join(settings.UPLOAD_DIR, "generated", "midi"), exist_ok=True)
    os.makedirs(os.path.join(settings.UPLOAD_DIR, "generated", "musicxml"), exist_ok=True)
    
    print(f"🚀 {settings.APP_NAME} v{settings.APP_VERSION} started successfully!")
    print(f"📊 Database: {settings.MONGODB_URL}")
    print(f"📁 Upload directory: {settings.UPLOAD_DIR}")


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event"""
    await close_mongo_connection()
    print("👋 Application shutdown complete")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "health": "/api/health"
    }


@app.get("/api/files/{file_path:path}")
async def serve_file(file_path: str):
    """Serve generated files"""
    full_path = os.path.join(settings.UPLOAD_DIR, file_path)
    
    if not os.path.exists(full_path):
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(full_path)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
