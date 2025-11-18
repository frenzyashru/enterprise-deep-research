"""Video processing tools implementation."""

import os
import json
import subprocess
import logging
from typing import Dict, Any, Optional, List
from pathlib import Path

logger = logging.getLogger(__name__)


class VideoToolRegistry:
    """Registry for video processing tools."""

    def __init__(self):
        self.tools = {}
        self._register_default_tools()

    def _register_default_tools(self):
        """Register default video processing tools."""
        self.register("analyze_video", analyze_video)
        self.register("encode_video", encode_video)
        self.register("generate_thumbnail", generate_thumbnail)
        self.register("compare_quality", compare_quality)
        self.register("extract_audio", extract_audio)
        self.register("detect_format", detect_format)
        self.register("optimize_video", optimize_video)

    def register(self, name: str, function):
        """Register a tool function."""
        self.tools[name] = function
        logger.info(f"Registered tool: {name}")

    def get_tool(self, name: str):
        """Get a tool function by name."""
        return self.tools.get(name)

    def list_tools(self) -> List[str]:
        """List all registered tools."""
        return list(self.tools.keys())


class VideoToolExecutor:
    """Executor for video processing tools."""

    def __init__(self, registry: Optional[VideoToolRegistry] = None):
        self.registry = registry or VideoToolRegistry()

    async def execute(self, tool_name: str, **kwargs) -> Dict[str, Any]:
        """Execute a tool with given parameters."""
        tool = self.registry.get_tool(tool_name)
        if not tool:
            raise ValueError(f"Tool not found: {tool_name}")

        try:
            logger.info(f"Executing tool: {tool_name} with params: {kwargs}")
            result = await tool(**kwargs) if hasattr(tool, '__await__') else tool(**kwargs)
            return {"success": True, "result": result}
        except Exception as e:
            logger.error(f"Error executing tool {tool_name}: {str(e)}")
            return {"success": False, "error": str(e)}


# Tool implementations

def run_ffmpeg_command(command: List[str]) -> Dict[str, Any]:
    """Run an FFmpeg command and return results."""
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=True
        )
        return {
            "success": True,
            "stdout": result.stdout,
            "stderr": result.stderr
        }
    except subprocess.CalledProcessError as e:
        return {
            "success": False,
            "error": str(e),
            "stdout": e.stdout,
            "stderr": e.stderr
        }


def analyze_video(video_path: str, detailed: bool = False) -> Dict[str, Any]:
    """
    Analyze a video file to extract metadata and quality metrics.

    Args:
        video_path: Path to the video file
        detailed: Perform detailed analysis

    Returns:
        Dictionary containing video analysis results
    """
    if not os.path.exists(video_path):
        return {"error": f"Video file not found: {video_path}"}

    # Use ffprobe to analyze video
    command = [
        'ffprobe',
        '-v', 'quiet',
        '-print_format', 'json',
        '-show_format',
        '-show_streams',
        video_path
    ]

    try:
        result = subprocess.run(command, capture_output=True, text=True, check=True)
        data = json.loads(result.stdout)

        # Extract video stream information
        video_stream = next((s for s in data['streams'] if s['codec_type'] == 'video'), None)
        audio_stream = next((s for s in data['streams'] if s['codec_type'] == 'audio'), None)
        format_info = data.get('format', {})

        analysis = {
            "video": {
                "codec": video_stream.get('codec_name') if video_stream else None,
                "resolution": f"{video_stream.get('width')}x{video_stream.get('height')}" if video_stream else None,
                "framerate": eval(video_stream.get('r_frame_rate', '0/1')) if video_stream else 0,
                "bitrate": int(video_stream.get('bit_rate', 0)) if video_stream else None,
                "duration": float(format_info.get('duration', 0)),
                "pixel_format": video_stream.get('pix_fmt') if video_stream else None,
            },
            "audio": {
                "codec": audio_stream.get('codec_name') if audio_stream else None,
                "bitrate": int(audio_stream.get('bit_rate', 0)) if audio_stream else None,
                "sample_rate": int(audio_stream.get('sample_rate', 0)) if audio_stream else None,
                "channels": audio_stream.get('channels') if audio_stream else None,
            } if audio_stream else None,
            "format": {
                "format_name": format_info.get('format_name'),
                "size": int(format_info.get('size', 0)),
                "bitrate": int(format_info.get('bit_rate', 0)),
                "duration": float(format_info.get('duration', 0)),
            },
            "file_path": video_path,
            "file_size_mb": round(int(format_info.get('size', 0)) / (1024 * 1024), 2),
        }

        return analysis

    except Exception as e:
        logger.error(f"Error analyzing video: {str(e)}")
        return {"error": str(e)}


def encode_video(
    input_path: str,
    output_path: str,
    codec: str = "h264",
    quality: str = "medium",
    resolution: Optional[str] = None,
    bitrate: Optional[str] = None
) -> Dict[str, Any]:
    """
    Encode or transcode a video file.

    Args:
        input_path: Path to input video
        output_path: Path for output video
        codec: Video codec (h264, h265, vp9, av1)
        quality: Quality preset (low, medium, high, ultra)
        resolution: Target resolution (e.g., "1920x1080")
        bitrate: Target bitrate (e.g., "2M")

    Returns:
        Dictionary containing encoding results
    """
    if not os.path.exists(input_path):
        return {"error": f"Input video not found: {input_path}"}

    # Codec mapping
    codec_map = {
        "h264": "libx264",
        "h265": "libx265",
        "vp8": "libvpx",
        "vp9": "libvpx-vp9",
        "av1": "libaom-av1",
    }

    # Quality presets (CRF values)
    crf_map = {
        "low": "28",
        "medium": "23",
        "high": "20",
        "ultra": "18",
    }

    video_codec = codec_map.get(codec, "libx264")
    crf = crf_map.get(quality, "23")

    command = [
        'ffmpeg',
        '-i', input_path,
        '-c:v', video_codec,
        '-crf', crf,
        '-c:a', 'aac',
        '-b:a', '128k',
    ]

    if resolution:
        command.extend(['-s', resolution])

    if bitrate:
        command.extend(['-b:v', bitrate])

    # Add codec-specific options
    if codec == "h264":
        command.extend(['-preset', 'medium', '-profile:v', 'high'])
    elif codec == "vp9":
        command.extend(['-cpu-used', '2'])

    command.extend(['-y', output_path])

    logger.info(f"Encoding video with command: {' '.join(command)}")
    result = run_ffmpeg_command(command)

    if result["success"]:
        return {
            "output_path": output_path,
            "input_path": input_path,
            "codec": codec,
            "quality": quality,
            "success": True
        }
    else:
        return result


def generate_thumbnail(
    video_path: str,
    output_path: str,
    timestamp: float = 0,
    width: int = 320
) -> Dict[str, Any]:
    """
    Generate a thumbnail from a video.

    Args:
        video_path: Path to video file
        output_path: Path for output thumbnail
        timestamp: Timestamp in seconds
        width: Thumbnail width

    Returns:
        Dictionary containing thumbnail generation results
    """
    if not os.path.exists(video_path):
        return {"error": f"Video file not found: {video_path}"}

    command = [
        'ffmpeg',
        '-ss', str(timestamp),
        '-i', video_path,
        '-vframes', '1',
        '-vf', f'scale={width}:-1',
        '-y',
        output_path
    ]

    result = run_ffmpeg_command(command)

    if result["success"]:
        return {
            "thumbnail_path": output_path,
            "timestamp": timestamp,
            "width": width,
            "success": True
        }
    else:
        return result


def compare_quality(source_path: str, encoded_path: str) -> Dict[str, Any]:
    """
    Compare quality between source and encoded video.

    Args:
        source_path: Path to source video
        encoded_path: Path to encoded video

    Returns:
        Dictionary containing quality comparison metrics
    """
    source_analysis = analyze_video(source_path)
    encoded_analysis = analyze_video(encoded_path)

    if "error" in source_analysis or "error" in encoded_analysis:
        return {"error": "Failed to analyze one or both videos"}

    comparison = {
        "source": source_analysis,
        "encoded": encoded_analysis,
        "size_reduction_percent": round(
            (1 - encoded_analysis["file_size_mb"] / source_analysis["file_size_mb"]) * 100, 2
        ) if source_analysis["file_size_mb"] > 0 else 0,
        "bitrate_reduction_percent": round(
            (1 - encoded_analysis["format"]["bitrate"] / source_analysis["format"]["bitrate"]) * 100, 2
        ) if source_analysis["format"]["bitrate"] > 0 else 0,
    }

    return comparison


def extract_audio(
    video_path: str,
    output_path: str,
    format: str = "mp3"
) -> Dict[str, Any]:
    """
    Extract audio from video.

    Args:
        video_path: Path to video file
        output_path: Path for output audio file
        format: Audio format (mp3, aac, wav)

    Returns:
        Dictionary containing extraction results
    """
    if not os.path.exists(video_path):
        return {"error": f"Video file not found: {video_path}"}

    command = [
        'ffmpeg',
        '-i', video_path,
        '-vn',
        '-acodec', 'libmp3lame' if format == 'mp3' else format,
        '-y',
        output_path
    ]

    result = run_ffmpeg_command(command)

    if result["success"]:
        return {
            "audio_path": output_path,
            "format": format,
            "success": True
        }
    else:
        return result


def detect_format(video_path: str) -> Dict[str, Any]:
    """
    Detect video format and codec information.

    Args:
        video_path: Path to video file

    Returns:
        Dictionary containing format detection results
    """
    return analyze_video(video_path)


def optimize_video(
    input_path: str,
    output_path: str,
    platform: str = "web"
) -> Dict[str, Any]:
    """
    Optimize video for specific platform.

    Args:
        input_path: Path to input video
        output_path: Path for output video
        platform: Target platform (web, youtube, instagram, twitter)

    Returns:
        Dictionary containing optimization results
    """
    platform_configs = {
        "web": {"codec": "h264", "quality": "medium", "resolution": "1920x1080"},
        "youtube": {"codec": "h264", "quality": "high", "resolution": "1920x1080"},
        "instagram": {"codec": "h264", "quality": "medium", "resolution": "1080x1080"},
        "twitter": {"codec": "h264", "quality": "medium", "resolution": "1280x720"},
    }

    config = platform_configs.get(platform, platform_configs["web"])
    return encode_video(input_path, output_path, **config)
