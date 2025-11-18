"""Video processing service layer."""

import os
import uuid
import logging
from typing import Dict, Any, Optional
from datetime import datetime
import asyncio

from models.video_processing import (
    VideoProcessingRequest,
    VideoProcessingResponse,
    ProcessingJob,
    VideoStatus,
    QualityMetrics,
)
from src.graph import process_video
from src.state import VideoProcessingStateInput

logger = logging.getLogger(__name__)


class VideoProcessingService:
    """
    Service for managing video processing operations.
    Provides high-level interface for video processing tasks.
    """

    def __init__(self):
        self.active_jobs: Dict[str, ProcessingJob] = {}

    async def submit_job(
        self, request: VideoProcessingRequest
    ) -> VideoProcessingResponse:
        """
        Submit a new video processing job.

        Args:
            request: Video processing request

        Returns:
            Video processing response with job details
        """
        # Generate job ID
        job_id = str(uuid.uuid4())

        logger.info(f"Submitting video processing job {job_id} for video {request.video_id}")

        # Create processing job
        job = ProcessingJob(
            job_id=job_id,
            video_id=request.video_id,
            status=VideoStatus.PENDING,
            source_path=request.source_path,
            processing_log=[
                f"[{datetime.utcnow().isoformat()}] Job created"
            ]
        )

        # Store job
        self.active_jobs[job_id] = job

        # Start processing in background
        asyncio.create_task(self._process_job(job_id, request))

        # Return initial response
        return VideoProcessingResponse(
            job_id=job.job_id,
            video_id=job.video_id,
            status=job.status,
            progress=job.progress,
            current_step=job.current_step,
        )

    async def _process_job(self, job_id: str, request: VideoProcessingRequest):
        """
        Process a video job asynchronously.

        Args:
            job_id: Job identifier
            request: Processing request
        """
        try:
            logger.info(f"Starting processing for job {job_id}")

            # Get job
            job = self.active_jobs.get(job_id)
            if not job:
                logger.error(f"Job {job_id} not found")
                return

            # Update job status
            job.status = VideoStatus.ANALYZING
            job.processing_log.append(
                f"[{datetime.utcnow().isoformat()}] Starting video processing"
            )

            # Run the processing graph
            result = await process_video(
                job_id=job_id,
                video_id=request.video_id,
                source_path=request.source_path,
                output_format=request.output_format.value,
                target_codec=request.target_codec.value,
                quality_preset=request.quality.value,
                target_resolution=request.target_resolution,
                target_bitrate=request.target_bitrate,
                generate_thumbnail=request.generate_thumbnail,
                perform_quality_analysis=request.perform_quality_analysis,
                llm_provider=request.llm_provider,
                llm_model=request.llm_model,
            )

            # Update job with results
            job.status = VideoStatus(result.status) if result.status != "failed" else VideoStatus.FAILED
            job.progress = result.progress
            job.output_path = result.output_path
            job.thumbnail_path = result.thumbnail_path
            job.processing_log = result.processing_log
            job.error_message = result.error_message
            job.completed_at = result.completed_at
            job.updated_at = datetime.utcnow()

            # Extract quality metrics
            if result.source_analysis:
                job.source_metrics = self._extract_metrics(result.source_analysis)

            if result.output_analysis:
                job.output_metrics = self._extract_metrics(result.output_analysis)

            logger.info(f"Job {job_id} completed with status: {job.status}")

        except Exception as e:
            logger.error(f"Error processing job {job_id}: {str(e)}")
            job = self.active_jobs.get(job_id)
            if job:
                job.status = VideoStatus.FAILED
                job.error_message = str(e)
                job.updated_at = datetime.utcnow()

    def _extract_metrics(self, analysis: Dict[str, Any]) -> QualityMetrics:
        """
        Extract quality metrics from analysis results.

        Args:
            analysis: Video analysis results

        Returns:
            QualityMetrics object
        """
        video_info = analysis.get("video", {})
        audio_info = analysis.get("audio", {})
        format_info = analysis.get("format", {})

        return QualityMetrics(
            resolution=video_info.get("resolution", "unknown"),
            bitrate=video_info.get("bitrate", 0),
            framerate=video_info.get("framerate", 0),
            codec=video_info.get("codec", "unknown"),
            duration=video_info.get("duration", 0),
            file_size=format_info.get("size", 0),
            audio_bitrate=audio_info.get("bitrate") if audio_info else None,
            audio_codec=audio_info.get("codec") if audio_info else None,
        )

    async def get_job_status(self, job_id: str) -> Optional[VideoProcessingResponse]:
        """
        Get the status of a processing job.

        Args:
            job_id: Job identifier

        Returns:
            Video processing response or None if not found
        """
        job = self.active_jobs.get(job_id)
        if not job:
            return None

        processing_time = None
        if job.completed_at and job.created_at:
            processing_time = (job.completed_at - job.created_at).total_seconds()

        return VideoProcessingResponse(
            job_id=job.job_id,
            video_id=job.video_id,
            status=job.status,
            progress=job.progress,
            current_step=job.current_step,
            output_path=job.output_path,
            thumbnail_path=job.thumbnail_path,
            source_metrics=job.source_metrics,
            output_metrics=job.output_metrics,
            error_message=job.error_message,
            processing_time=processing_time,
        )

    async def list_jobs(self) -> list[VideoProcessingResponse]:
        """
        List all processing jobs.

        Returns:
            List of video processing responses
        """
        jobs = []
        for job_id in self.active_jobs:
            job_status = await self.get_job_status(job_id)
            if job_status:
                jobs.append(job_status)
        return jobs

    async def cancel_job(self, job_id: str) -> bool:
        """
        Cancel a processing job.

        Args:
            job_id: Job identifier

        Returns:
            True if cancelled successfully, False otherwise
        """
        job = self.active_jobs.get(job_id)
        if not job:
            return False

        if job.status in [VideoStatus.COMPLETED, VideoStatus.FAILED]:
            return False

        job.status = VideoStatus.FAILED
        job.error_message = "Job cancelled by user"
        job.updated_at = datetime.utcnow()
        logger.info(f"Job {job_id} cancelled")

        return True
