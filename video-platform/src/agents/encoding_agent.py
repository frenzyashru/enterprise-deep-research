"""Video Encoding Agent - Handles video encoding and transcoding."""

import logging
import os
from typing import Dict, Any
from datetime import datetime
from pathlib import Path
from ..tools.video_tools import encode_video, generate_thumbnail
from ..configuration import QUALITY_PRESETS, CODEC_CONFIGS

logger = logging.getLogger(__name__)


class VideoEncodingAgent:
    """
    Specialized agent for video encoding and transcoding operations.
    Handles conversion between formats, codecs, and quality levels.
    """

    def __init__(self):
        self.name = "video_encoding_agent"

    async def encode(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Encode the video to the target format and quality.

        Args:
            state: Current processing state

        Returns:
            Updated state with encoding results
        """
        logger.info(f"Encoding Agent: Starting video encoding")

        state["status"] = "encoding"
        state["current_step"] = "encode_video"
        state["progress"] = 30.0
        state["processing_log"].append(
            f"[{datetime.utcnow().isoformat()}] Encoding Agent: Starting video encoding"
        )
        state["started_at"] = datetime.utcnow()

        try:
            # Get encoding parameters
            source_path = state.get("source_path")
            output_format = state.get("output_format", "mp4")
            target_codec = state.get("target_codec", "h264")
            quality = state.get("quality_preset", "medium")
            target_resolution = state.get("target_resolution")
            target_bitrate = state.get("target_bitrate")

            # Generate output path
            output_dir = state.get("config", {}).get("output_dir", "./outputs")
            os.makedirs(output_dir, exist_ok=True)

            video_id = state.get("video_id")
            output_filename = f"{video_id}_encoded.{output_format}"
            output_path = os.path.join(output_dir, output_filename)

            state["output_path"] = output_path

            logger.info(
                f"Encoding Agent: Encoding {source_path} to {output_path} "
                f"(codec: {target_codec}, quality: {quality})"
            )

            # Perform encoding
            encoding_result = encode_video(
                input_path=source_path,
                output_path=output_path,
                codec=target_codec,
                quality=quality,
                resolution=target_resolution,
                bitrate=f"{target_bitrate}k" if target_bitrate else None
            )

            if "error" in encoding_result or not encoding_result.get("success"):
                raise Exception(encoding_result.get("error", "Encoding failed"))

            state["progress"] = 60.0
            state["processing_log"].append(
                f"[{datetime.utcnow().isoformat()}] Encoding Agent: Encoding completed - "
                f"Output: {output_path}"
            )

            logger.info("Encoding Agent: Video encoding completed successfully")

        except Exception as e:
            logger.error(f"Encoding Agent: Error during encoding: {str(e)}")
            state["error_message"] = f"Encoding failed: {str(e)}"
            state["status"] = "failed"
            state["warnings"].append(f"Encoding error: {str(e)}")

        return state

    async def generate_thumbnail(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a thumbnail from the video.

        Args:
            state: Current processing state

        Returns:
            Updated state with thumbnail path
        """
        logger.info("Encoding Agent: Generating video thumbnail")

        state["current_step"] = "generate_thumbnail"
        state["processing_log"].append(
            f"[{datetime.utcnow().isoformat()}] Encoding Agent: Generating thumbnail"
        )

        try:
            source_path = state.get("source_path")
            thumbnail_dir = state.get("config", {}).get("thumbnail_dir", "./thumbnails")
            os.makedirs(thumbnail_dir, exist_ok=True)

            video_id = state.get("video_id")
            thumbnail_filename = f"{video_id}_thumbnail.jpg"
            thumbnail_path = os.path.join(thumbnail_dir, thumbnail_filename)

            # Get video duration to extract thumbnail from middle
            source_analysis = state.get("source_analysis", {})
            duration = source_analysis.get("video", {}).get("duration", 0)
            timestamp = duration / 2 if duration > 0 else 0

            # Generate thumbnail
            thumbnail_result = generate_thumbnail(
                video_path=source_path,
                output_path=thumbnail_path,
                timestamp=timestamp,
                width=320
            )

            if "error" in thumbnail_result or not thumbnail_result.get("success"):
                raise Exception(thumbnail_result.get("error", "Thumbnail generation failed"))

            state["thumbnail_path"] = thumbnail_path
            state["progress"] = 25.0
            state["processing_log"].append(
                f"[{datetime.utcnow().isoformat()}] Encoding Agent: Thumbnail generated - "
                f"{thumbnail_path}"
            )

            logger.info("Encoding Agent: Thumbnail generated successfully")

        except Exception as e:
            logger.error(f"Encoding Agent: Error generating thumbnail: {str(e)}")
            state["warnings"].append(f"Thumbnail generation failed: {str(e)}")

        return state

    async def optimize_settings(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Optimize encoding settings based on source video analysis.

        Args:
            state: Current processing state

        Returns:
            Updated state with optimized settings
        """
        logger.info("Encoding Agent: Optimizing encoding settings")

        try:
            source_analysis = state.get("source_analysis", {})
            source_video = source_analysis.get("video", {})

            # Get source properties
            source_resolution = source_video.get("resolution")
            source_bitrate = source_video.get("bitrate")
            source_codec = source_video.get("codec")

            recommendations = []

            # Resolution optimization
            if source_resolution:
                width, height = map(int, source_resolution.split("x"))
                if width > 1920 and not state.get("target_resolution"):
                    recommendations.append(
                        "Consider downscaling to 1920x1080 for better compatibility and smaller file size"
                    )

            # Codec optimization
            if source_codec in ["mpeg4", "mpeg2"]:
                recommendations.append(
                    "Source uses older codec, encoding to H.264 will improve efficiency"
                )

            # Bitrate optimization
            if source_bitrate and source_bitrate > 5000000:  # > 5 Mbps
                recommendations.append(
                    "High source bitrate detected, consider using 'high' or 'ultra' quality preset"
                )

            if recommendations:
                state["optimization_suggestions"].extend([
                    {"agent": "encoding", "suggestion": rec} for rec in recommendations
                ])
                state["processing_log"].append(
                    f"[{datetime.utcnow().isoformat()}] Encoding Agent: "
                    f"Generated {len(recommendations)} optimization suggestions"
                )

        except Exception as e:
            logger.error(f"Encoding Agent: Error optimizing settings: {str(e)}")
            state["warnings"].append(f"Settings optimization failed: {str(e)}")

        return state
