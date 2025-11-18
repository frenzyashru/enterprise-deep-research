"""Video processing data models."""

from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


class VideoStatus(str, Enum):
    """Video processing status."""
    PENDING = "pending"
    ANALYZING = "analyzing"
    ENCODING = "encoding"
    QUALITY_CHECK = "quality_check"
    COMPLETED = "completed"
    FAILED = "failed"


class VideoFormat(str, Enum):
    """Supported video formats."""
    MP4 = "mp4"
    WEBM = "webm"
    AVI = "avi"
    MOV = "mov"
    MKV = "mkv"
    FLV = "flv"


class VideoCodec(str, Enum):
    """Supported video codecs."""
    H264 = "h264"
    H265 = "h265"
    VP8 = "vp8"
    VP9 = "vp9"
    AV1 = "av1"


class VideoQuality(str, Enum):
    """Video quality presets."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    ULTRA = "ultra"


class QualityMetrics(BaseModel):
    """Video quality analysis metrics."""
    resolution: str = Field(description="Video resolution (e.g., 1920x1080)")
    bitrate: int = Field(description="Video bitrate in kbps")
    framerate: float = Field(description="Video framerate (fps)")
    codec: str = Field(description="Video codec used")
    duration: float = Field(description="Video duration in seconds")
    file_size: int = Field(description="File size in bytes")
    quality_score: Optional[float] = Field(default=None, description="Quality score (0-100)")
    audio_bitrate: Optional[int] = Field(default=None, description="Audio bitrate in kbps")
    audio_codec: Optional[str] = Field(default=None, description="Audio codec")


class VideoProcessingRequest(BaseModel):
    """Request model for video processing."""
    video_id: str = Field(description="Unique video identifier")
    source_path: str = Field(description="Path to source video file")
    output_format: VideoFormat = Field(default=VideoFormat.MP4, description="Output format")
    target_codec: VideoCodec = Field(default=VideoCodec.H264, description="Target codec")
    quality: VideoQuality = Field(default=VideoQuality.MEDIUM, description="Quality preset")
    target_resolution: Optional[str] = Field(default=None, description="Target resolution (e.g., 1920x1080)")
    target_bitrate: Optional[int] = Field(default=None, description="Target bitrate in kbps")
    generate_thumbnail: bool = Field(default=True, description="Generate thumbnail")
    perform_quality_analysis: bool = Field(default=True, description="Perform quality analysis")
    llm_provider: Optional[str] = Field(default=None, description="LLM provider for AI tasks")
    llm_model: Optional[str] = Field(default=None, description="LLM model for AI tasks")


class ProcessingJob(BaseModel):
    """Processing job tracking."""
    job_id: str = Field(description="Unique job identifier")
    video_id: str = Field(description="Video identifier")
    status: VideoStatus = Field(default=VideoStatus.PENDING, description="Current status")
    progress: float = Field(default=0.0, description="Progress percentage (0-100)")
    current_step: str = Field(default="", description="Current processing step")
    source_path: str = Field(description="Source video path")
    output_path: Optional[str] = Field(default=None, description="Output video path")
    thumbnail_path: Optional[str] = Field(default=None, description="Thumbnail path")
    source_metrics: Optional[QualityMetrics] = Field(default=None, description="Source video metrics")
    output_metrics: Optional[QualityMetrics] = Field(default=None, description="Output video metrics")
    error_message: Optional[str] = Field(default=None, description="Error message if failed")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")
    completed_at: Optional[datetime] = Field(default=None, description="Completion timestamp")
    processing_log: List[str] = Field(default_factory=list, description="Processing logs")


class VideoProcessingResponse(BaseModel):
    """Response model for video processing."""
    job_id: str
    video_id: str
    status: VideoStatus
    progress: float
    current_step: str
    output_path: Optional[str] = None
    thumbnail_path: Optional[str] = None
    source_metrics: Optional[QualityMetrics] = None
    output_metrics: Optional[QualityMetrics] = None
    error_message: Optional[str] = None
    processing_time: Optional[float] = None
