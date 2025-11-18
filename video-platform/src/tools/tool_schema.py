"""Tool schemas for video processing operations."""

from typing import Dict, Any, List
from pydantic import BaseModel, Field
from enum import Enum


class ToolParameterType(str, Enum):
    """Tool parameter types."""
    STRING = "string"
    INTEGER = "integer"
    NUMBER = "number"
    BOOLEAN = "boolean"
    ARRAY = "array"
    OBJECT = "object"


class ToolParameter(BaseModel):
    """Tool parameter definition."""
    name: str
    type: ToolParameterType
    description: str
    required: bool = False
    default: Any = None


class Tool(BaseModel):
    """Tool definition."""
    name: str
    description: str
    parameters: List[ToolParameter]
    category: str


# Video processing tool definitions
VIDEO_PROCESSING_TOOLS = [
    Tool(
        name="analyze_video",
        description="Analyze a video file to extract metadata, quality metrics, and technical information",
        category="analysis",
        parameters=[
            ToolParameter(
                name="video_path",
                type=ToolParameterType.STRING,
                description="Path to the video file",
                required=True
            ),
            ToolParameter(
                name="detailed",
                type=ToolParameterType.BOOLEAN,
                description="Perform detailed analysis including frame-by-frame inspection",
                default=False
            ),
        ]
    ),
    Tool(
        name="encode_video",
        description="Encode or transcode a video file to a different format, codec, or quality",
        category="encoding",
        parameters=[
            ToolParameter(
                name="input_path",
                type=ToolParameterType.STRING,
                description="Path to the input video file",
                required=True
            ),
            ToolParameter(
                name="output_path",
                type=ToolParameterType.STRING,
                description="Path for the output video file",
                required=True
            ),
            ToolParameter(
                name="codec",
                type=ToolParameterType.STRING,
                description="Video codec (h264, h265, vp9, av1)",
                default="h264"
            ),
            ToolParameter(
                name="quality",
                type=ToolParameterType.STRING,
                description="Quality preset (low, medium, high, ultra)",
                default="medium"
            ),
            ToolParameter(
                name="resolution",
                type=ToolParameterType.STRING,
                description="Target resolution (e.g., 1920x1080)",
                required=False
            ),
        ]
    ),
    Tool(
        name="generate_thumbnail",
        description="Generate a thumbnail image from a video at a specific timestamp",
        category="processing",
        parameters=[
            ToolParameter(
                name="video_path",
                type=ToolParameterType.STRING,
                description="Path to the video file",
                required=True
            ),
            ToolParameter(
                name="output_path",
                type=ToolParameterType.STRING,
                description="Path for the output thumbnail image",
                required=True
            ),
            ToolParameter(
                name="timestamp",
                type=ToolParameterType.NUMBER,
                description="Timestamp in seconds for thumbnail extraction",
                default=0
            ),
            ToolParameter(
                name="width",
                type=ToolParameterType.INTEGER,
                description="Thumbnail width in pixels",
                default=320
            ),
        ]
    ),
    Tool(
        name="compare_quality",
        description="Compare quality metrics between two video files",
        category="analysis",
        parameters=[
            ToolParameter(
                name="source_path",
                type=ToolParameterType.STRING,
                description="Path to the source video file",
                required=True
            ),
            ToolParameter(
                name="encoded_path",
                type=ToolParameterType.STRING,
                description="Path to the encoded video file",
                required=True
            ),
        ]
    ),
    Tool(
        name="extract_audio",
        description="Extract audio track from a video file",
        category="processing",
        parameters=[
            ToolParameter(
                name="video_path",
                type=ToolParameterType.STRING,
                description="Path to the video file",
                required=True
            ),
            ToolParameter(
                name="output_path",
                type=ToolParameterType.STRING,
                description="Path for the output audio file",
                required=True
            ),
            ToolParameter(
                name="format",
                type=ToolParameterType.STRING,
                description="Audio format (mp3, aac, wav)",
                default="mp3"
            ),
        ]
    ),
    Tool(
        name="detect_format",
        description="Detect and identify video file format and codec information",
        category="analysis",
        parameters=[
            ToolParameter(
                name="video_path",
                type=ToolParameterType.STRING,
                description="Path to the video file",
                required=True
            ),
        ]
    ),
    Tool(
        name="optimize_video",
        description="Optimize video file for web streaming or specific platform",
        category="optimization",
        parameters=[
            ToolParameter(
                name="input_path",
                type=ToolParameterType.STRING,
                description="Path to the input video file",
                required=True
            ),
            ToolParameter(
                name="output_path",
                type=ToolParameterType.STRING,
                description="Path for the output optimized video",
                required=True
            ),
            ToolParameter(
                name="platform",
                type=ToolParameterType.STRING,
                description="Target platform (web, youtube, instagram, twitter)",
                default="web"
            ),
        ]
    ),
]


# Tool function definitions for LLM function calling
VIDEO_ANALYSIS_FUNCTION = {
    "type": "function",
    "function": {
        "name": "analyze_video",
        "description": "Analyze a video file to extract metadata, quality metrics, and technical information",
        "parameters": {
            "type": "object",
            "properties": {
                "video_path": {
                    "type": "string",
                    "description": "Path to the video file"
                },
                "detailed": {
                    "type": "boolean",
                    "description": "Perform detailed analysis including frame-by-frame inspection"
                }
            },
            "required": ["video_path"]
        }
    }
}

VIDEO_ENCODING_FUNCTION = {
    "type": "function",
    "function": {
        "name": "encode_video",
        "description": "Encode or transcode a video file to a different format, codec, or quality",
        "parameters": {
            "type": "object",
            "properties": {
                "input_path": {"type": "string", "description": "Path to the input video file"},
                "output_path": {"type": "string", "description": "Path for the output video file"},
                "codec": {"type": "string", "description": "Video codec (h264, h265, vp9, av1)"},
                "quality": {"type": "string", "description": "Quality preset (low, medium, high, ultra)"},
                "resolution": {"type": "string", "description": "Target resolution (e.g., 1920x1080)"}
            },
            "required": ["input_path", "output_path"]
        }
    }
}
