"""Configuration management for video processing platform."""

import os
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class LLMProvider(str, Enum):
    """Supported LLM providers."""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    GROQ = "groq"
    SAMBANOVA = "sambanova"


class VideoProcessingBackend(str, Enum):
    """Video processing backend."""
    FFMPEG = "ffmpeg"
    OPENCV = "opencv"
    MOVIEPY = "moviepy"


class Configuration(BaseModel):
    """Platform configuration."""

    # LLM Configuration
    llm_provider: LLMProvider = Field(
        default=LLMProvider.OPENAI,
        description="Default LLM provider"
    )
    llm_model: Optional[str] = Field(
        default=None,
        description="Default LLM model (provider-specific)"
    )

    # Video Processing Configuration
    video_backend: VideoProcessingBackend = Field(
        default=VideoProcessingBackend.FFMPEG,
        description="Video processing backend"
    )
    max_video_size_mb: int = Field(
        default=500,
        description="Maximum video file size in MB"
    )
    max_concurrent_jobs: int = Field(
        default=3,
        description="Maximum concurrent processing jobs"
    )

    # Storage Configuration
    upload_dir: str = Field(
        default="./uploads",
        description="Directory for uploaded videos"
    )
    output_dir: str = Field(
        default="./outputs",
        description="Directory for processed videos"
    )
    temp_dir: str = Field(
        default="./temp",
        description="Directory for temporary files"
    )
    thumbnail_dir: str = Field(
        default="./thumbnails",
        description="Directory for thumbnails"
    )

    # Quality Settings
    default_video_codec: str = Field(
        default="h264",
        description="Default video codec"
    )
    default_audio_codec: str = Field(
        default="aac",
        description="Default audio codec"
    )
    default_quality: str = Field(
        default="medium",
        description="Default quality preset"
    )

    # AI Enhancement Settings
    enable_ai_analysis: bool = Field(
        default=True,
        description="Enable AI-powered video analysis"
    )
    enable_ai_recommendations: bool = Field(
        default=True,
        description="Enable AI-generated recommendations"
    )

    @classmethod
    def from_env(cls) -> "Configuration":
        """Load configuration from environment variables."""
        return cls(
            llm_provider=LLMProvider(os.getenv("LLM_PROVIDER", "openai")),
            llm_model=os.getenv("LLM_MODEL"),
            video_backend=VideoProcessingBackend(
                os.getenv("VIDEO_BACKEND", "ffmpeg")
            ),
            max_video_size_mb=int(os.getenv("MAX_VIDEO_SIZE_MB", "500")),
            max_concurrent_jobs=int(os.getenv("MAX_CONCURRENT_JOBS", "3")),
            upload_dir=os.getenv("UPLOAD_DIR", "./uploads"),
            output_dir=os.getenv("OUTPUT_DIR", "./outputs"),
            temp_dir=os.getenv("TEMP_DIR", "./temp"),
            thumbnail_dir=os.getenv("THUMBNAIL_DIR", "./thumbnails"),
            default_video_codec=os.getenv("DEFAULT_VIDEO_CODEC", "h264"),
            default_audio_codec=os.getenv("DEFAULT_AUDIO_CODEC", "aac"),
            default_quality=os.getenv("DEFAULT_QUALITY", "medium"),
            enable_ai_analysis=os.getenv("ENABLE_AI_ANALYSIS", "true").lower() == "true",
            enable_ai_recommendations=os.getenv("ENABLE_AI_RECOMMENDATIONS", "true").lower() == "true",
        )


# Quality presets for different use cases
QUALITY_PRESETS = {
    "low": {
        "video_bitrate": "500k",
        "audio_bitrate": "64k",
        "crf": 28,
        "preset": "fast",
    },
    "medium": {
        "video_bitrate": "1500k",
        "audio_bitrate": "128k",
        "crf": 23,
        "preset": "medium",
    },
    "high": {
        "video_bitrate": "3000k",
        "audio_bitrate": "192k",
        "crf": 20,
        "preset": "slow",
    },
    "ultra": {
        "video_bitrate": "6000k",
        "audio_bitrate": "256k",
        "crf": 18,
        "preset": "slower",
    },
}


# Codec configurations
CODEC_CONFIGS = {
    "h264": {
        "codec": "libx264",
        "pixel_format": "yuv420p",
        "profile": "high",
        "level": "4.1",
    },
    "h265": {
        "codec": "libx265",
        "pixel_format": "yuv420p",
        "profile": "main",
    },
    "vp8": {
        "codec": "libvpx",
        "pixel_format": "yuv420p",
    },
    "vp9": {
        "codec": "libvpx-vp9",
        "pixel_format": "yuv420p",
    },
    "av1": {
        "codec": "libaom-av1",
        "pixel_format": "yuv420p",
        "cpu-used": "4",
    },
}
