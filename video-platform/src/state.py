"""State management for video processing workflow."""

from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from datetime import datetime


class VideoProcessingState(BaseModel):
    """
    State for the video processing graph workflow.
    Similar to EDR's SummaryState, this tracks the entire video processing pipeline.
    """

    # Core identifiers
    job_id: str = Field(description="Unique job identifier")
    video_id: str = Field(description="Video identifier")

    # File paths
    source_path: str = Field(description="Source video file path")
    output_path: Optional[str] = Field(default=None, description="Output video file path")
    thumbnail_path: Optional[str] = Field(default=None, description="Thumbnail file path")
    temp_path: Optional[str] = Field(default=None, description="Temporary processing path")

    # Processing configuration
    output_format: str = Field(default="mp4", description="Output video format")
    target_codec: str = Field(default="h264", description="Target video codec")
    quality_preset: str = Field(default="medium", description="Quality preset")
    target_resolution: Optional[str] = Field(default=None, description="Target resolution")
    target_bitrate: Optional[int] = Field(default=None, description="Target bitrate in kbps")
    generate_thumbnail: bool = Field(default=True, description="Generate thumbnail")
    perform_quality_analysis: bool = Field(default=True, description="Perform quality analysis")

    # Processing state
    status: str = Field(default="pending", description="Current processing status")
    progress: float = Field(default=0.0, description="Progress percentage (0-100)")
    current_step: str = Field(default="", description="Current processing step")
    processing_complete: bool = Field(default=False, description="Whether processing is complete")

    # Analysis results
    source_analysis: Dict[str, Any] = Field(default_factory=dict, description="Source video analysis")
    output_analysis: Dict[str, Any] = Field(default_factory=dict, description="Output video analysis")
    quality_metrics: Dict[str, Any] = Field(default_factory=dict, description="Quality comparison metrics")

    # AI/LLM configuration
    llm_provider: Optional[str] = Field(default=None, description="LLM provider")
    llm_model: Optional[str] = Field(default=None, description="LLM model")

    # Processing logs and metadata
    processing_log: List[str] = Field(default_factory=list, description="Processing activity log")
    error_message: Optional[str] = Field(default=None, description="Error message if processing failed")
    warnings: List[str] = Field(default_factory=list, description="Processing warnings")

    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    started_at: Optional[datetime] = Field(default=None, description="Processing start timestamp")
    completed_at: Optional[datetime] = Field(default=None, description="Processing completion timestamp")

    # Advanced features
    ai_enhancement_enabled: bool = Field(default=False, description="Enable AI-based enhancements")
    ai_recommendations: List[str] = Field(default_factory=list, description="AI-generated recommendations")
    optimization_suggestions: List[Dict[str, Any]] = Field(
        default_factory=list, description="Optimization suggestions"
    )

    # Configuration
    config: Dict[str, Any] = Field(default_factory=dict, description="Additional configuration")


class VideoProcessingStateInput(BaseModel):
    """
    Input model for video processing workflow.
    """
    job_id: str
    video_id: str
    source_path: str
    output_format: str = "mp4"
    target_codec: str = "h264"
    quality_preset: str = "medium"
    target_resolution: Optional[str] = None
    target_bitrate: Optional[int] = None
    generate_thumbnail: bool = True
    perform_quality_analysis: bool = True
    llm_provider: Optional[str] = None
    llm_model: Optional[str] = None
    ai_enhancement_enabled: bool = False
    config: Optional[Dict[str, Any]] = None


class VideoProcessingStateOutput(BaseModel):
    """
    Output model for video processing workflow.
    """
    job_id: str
    video_id: str
    status: str
    progress: float
    output_path: Optional[str]
    thumbnail_path: Optional[str]
    source_analysis: Dict[str, Any]
    output_analysis: Dict[str, Any]
    quality_metrics: Dict[str, Any]
    processing_log: List[str]
    error_message: Optional[str]
    warnings: List[str]
    processing_complete: bool
    created_at: datetime
    completed_at: Optional[datetime]
    ai_recommendations: List[str]
    optimization_suggestions: List[Dict[str, Any]]
