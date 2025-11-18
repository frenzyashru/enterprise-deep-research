"""
Video Processing Platform - Main Application

A multi-agent video coding platform built using the same architectural principles
as Enterprise Deep Research (EDR):
- Multi-agent architecture with specialized agents
- LangGraph workflows for orchestration
- FastAPI backend with RESTful APIs
- Real-time streaming and progress tracking
- Modular and extensible design
"""

import os
import logging
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

# Application version
VERSION = "v1.0.0"

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Video Processing Platform API",
    description="AI-powered video encoding and processing platform with multi-agent architecture",
    version=VERSION,
)

# Load environment variables
load_dotenv(override=True)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import routers
try:
    from routers.video_processing import router as video_router
    logger.info("Successfully imported routers")
except ImportError as e:
    logger.error(f"Error importing routers: {e}")
    raise

# Include routers
app.include_router(video_router)


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Video Processing Platform API",
        "version": VERSION,
        "description": "Multi-agent video coding platform built with LangGraph",
        "endpoints": {
            "POST /api/video/upload": "Upload a video file",
            "POST /api/video/process": "Submit a video processing job",
            "GET /api/video/status/{job_id}": "Get job status",
            "GET /api/video/jobs": "List all jobs",
            "GET /api/video/download/{job_id}": "Download processed video",
            "GET /api/video/thumbnail/{job_id}": "Get video thumbnail",
            "GET /api/video/stream/{job_id}": "Stream real-time progress updates",
            "GET /api/video/storage/stats": "Get storage statistics",
        },
        "documentation": "/docs",
        "architecture": {
            "agents": [
                "Master Video Agent - Orchestrates workflow",
                "Analysis Agent - Analyzes video properties",
                "Encoding Agent - Handles video encoding",
                "Quality Agent - Performs quality assurance"
            ],
            "workflow": "LangGraph-based state management",
            "tools": [
                "FFmpeg integration",
                "Video analysis",
                "Quality comparison",
                "Thumbnail generation"
            ]
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "version": VERSION,
    }


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Global exception handler."""
    logger.error(f"Unhandled error: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "error": str(exc)}
    )


if __name__ == "__main__":
    import uvicorn
    logger.info(f"Starting Video Processing Platform {VERSION}")
    uvicorn.run(
        "video_app:app",
        host="0.0.0.0",
        port=8001,
        reload=True,
        log_level="info"
    )
