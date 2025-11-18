"""Video processing API router."""

import os
import uuid
import logging
from typing import List, Optional
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse
from sse_starlette.sse import EventSourceResponse
import asyncio

from models.video_processing import (
    VideoProcessingRequest,
    VideoProcessingResponse,
    VideoFormat,
    VideoCodec,
    VideoQuality,
)
from services.video_processing import VideoProcessingService
from services.storage import StorageService

logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/api/video", tags=["video"])

# Initialize services
video_service = VideoProcessingService()
storage_service = StorageService()


@router.post("/upload", response_model=dict)
async def upload_video(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = None,
) -> dict:
    """
    Upload a video file.

    Args:
        file: Video file to upload

    Returns:
        Upload confirmation with video_id
    """
    try:
        # Generate video ID
        video_id = str(uuid.uuid4())

        logger.info(f"Uploading video: {file.filename} (ID: {video_id})")

        # Read file content
        content = await file.read()

        # Save file
        file_path = await storage_service.save_upload(
            file_content=content,
            filename=file.filename,
            video_id=video_id
        )

        return {
            "success": True,
            "video_id": video_id,
            "filename": file.filename,
            "file_path": file_path,
            "file_size": len(content),
        }

    except Exception as e:
        logger.error(f"Error uploading video: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/process", response_model=VideoProcessingResponse)
async def process_video(
    video_id: str = Form(...),
    source_path: str = Form(...),
    output_format: VideoFormat = Form(VideoFormat.MP4),
    target_codec: VideoCodec = Form(VideoCodec.H264),
    quality: VideoQuality = Form(VideoQuality.MEDIUM),
    target_resolution: Optional[str] = Form(None),
    target_bitrate: Optional[int] = Form(None),
    generate_thumbnail: bool = Form(True),
    perform_quality_analysis: bool = Form(True),
) -> VideoProcessingResponse:
    """
    Submit a video processing job.

    Args:
        video_id: Video identifier
        source_path: Path to source video
        output_format: Output video format
        target_codec: Target video codec
        quality: Quality preset
        target_resolution: Target resolution (optional)
        target_bitrate: Target bitrate (optional)
        generate_thumbnail: Generate thumbnail flag
        perform_quality_analysis: Perform quality analysis flag

    Returns:
        Video processing response
    """
    try:
        # Create processing request
        request = VideoProcessingRequest(
            video_id=video_id,
            source_path=source_path,
            output_format=output_format,
            target_codec=target_codec,
            quality=quality,
            target_resolution=target_resolution,
            target_bitrate=target_bitrate,
            generate_thumbnail=generate_thumbnail,
            perform_quality_analysis=perform_quality_analysis,
        )

        # Submit job
        response = await video_service.submit_job(request)

        return response

    except Exception as e:
        logger.error(f"Error processing video: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status/{job_id}", response_model=VideoProcessingResponse)
async def get_job_status(job_id: str) -> VideoProcessingResponse:
    """
    Get the status of a processing job.

    Args:
        job_id: Job identifier

    Returns:
        Video processing response
    """
    try:
        response = await video_service.get_job_status(job_id)

        if not response:
            raise HTTPException(status_code=404, detail="Job not found")

        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting job status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/jobs", response_model=List[VideoProcessingResponse])
async def list_jobs() -> List[VideoProcessingResponse]:
    """
    List all processing jobs.

    Returns:
        List of video processing responses
    """
    try:
        jobs = await video_service.list_jobs()
        return jobs

    except Exception as e:
        logger.error(f"Error listing jobs: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/job/{job_id}")
async def cancel_job(job_id: str) -> dict:
    """
    Cancel a processing job.

    Args:
        job_id: Job identifier

    Returns:
        Cancellation confirmation
    """
    try:
        success = await video_service.cancel_job(job_id)

        if not success:
            raise HTTPException(status_code=404, detail="Job not found or already completed")

        return {"success": True, "message": "Job cancelled successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error cancelling job: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/download/{job_id}")
async def download_video(job_id: str) -> FileResponse:
    """
    Download processed video.

    Args:
        job_id: Job identifier

    Returns:
        Video file
    """
    try:
        response = await video_service.get_job_status(job_id)

        if not response:
            raise HTTPException(status_code=404, detail="Job not found")

        if not response.output_path:
            raise HTTPException(status_code=404, detail="Output video not available")

        if not os.path.exists(response.output_path):
            raise HTTPException(status_code=404, detail="Output file not found")

        return FileResponse(
            path=response.output_path,
            filename=os.path.basename(response.output_path),
            media_type="video/mp4",
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading video: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/thumbnail/{job_id}")
async def get_thumbnail(job_id: str) -> FileResponse:
    """
    Get video thumbnail.

    Args:
        job_id: Job identifier

    Returns:
        Thumbnail image
    """
    try:
        response = await video_service.get_job_status(job_id)

        if not response:
            raise HTTPException(status_code=404, detail="Job not found")

        if not response.thumbnail_path:
            raise HTTPException(status_code=404, detail="Thumbnail not available")

        if not os.path.exists(response.thumbnail_path):
            raise HTTPException(status_code=404, detail="Thumbnail file not found")

        return FileResponse(
            path=response.thumbnail_path,
            filename=os.path.basename(response.thumbnail_path),
            media_type="image/jpeg",
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting thumbnail: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stream/{job_id}")
async def stream_progress(job_id: str):
    """
    Stream real-time progress updates for a job.

    Args:
        job_id: Job identifier

    Returns:
        Server-sent events stream
    """
    async def event_generator():
        """Generate progress events."""
        while True:
            try:
                # Get current status
                response = await video_service.get_job_status(job_id)

                if not response:
                    yield {
                        "event": "error",
                        "data": {"error": "Job not found"}
                    }
                    break

                # Send progress update
                yield {
                    "event": "progress",
                    "data": response.dict()
                }

                # Stop if job is complete
                if response.status in ["completed", "failed"]:
                    yield {
                        "event": "complete",
                        "data": response.dict()
                    }
                    break

                # Wait before next update
                await asyncio.sleep(1)

            except Exception as e:
                logger.error(f"Error in progress stream: {str(e)}")
                yield {
                    "event": "error",
                    "data": {"error": str(e)}
                }
                break

    return EventSourceResponse(event_generator())


@router.get("/storage/stats")
async def get_storage_stats() -> dict:
    """
    Get storage statistics.

    Returns:
        Storage statistics
    """
    try:
        stats = storage_service.get_storage_stats()
        return stats

    except Exception as e:
        logger.error(f"Error getting storage stats: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
