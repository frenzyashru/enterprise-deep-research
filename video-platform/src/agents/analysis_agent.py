"""Video Analysis Agent - Analyzes video properties and metadata."""

import logging
from typing import Dict, Any
from datetime import datetime
from ..tools.video_tools import analyze_video

logger = logging.getLogger(__name__)


class VideoAnalysisAgent:
    """
    Specialized agent for video analysis tasks.
    Analyzes video files to extract metadata, quality metrics, and technical information.
    """

    def __init__(self):
        self.name = "video_analysis_agent"

    async def analyze_source_video(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze the source video file.

        Args:
            state: Current processing state

        Returns:
            Updated state with source video analysis
        """
        logger.info(f"Analysis Agent: Analyzing source video {state.get('source_path')}")

        state["status"] = "analyzing"
        state["current_step"] = "analyze_source"
        state["progress"] = 10.0
        state["processing_log"].append(
            f"[{datetime.utcnow().isoformat()}] Analysis Agent: Starting source video analysis"
        )

        try:
            source_path = state.get("source_path")
            if not source_path:
                raise ValueError("Source path not provided")

            # Perform video analysis
            analysis_result = analyze_video(source_path, detailed=True)

            if "error" in analysis_result:
                raise Exception(analysis_result["error"])

            state["source_analysis"] = analysis_result
            state["progress"] = 20.0
            state["processing_log"].append(
                f"[{datetime.utcnow().isoformat()}] Analysis Agent: Source analysis completed - "
                f"Resolution: {analysis_result.get('video', {}).get('resolution')}, "
                f"Codec: {analysis_result.get('video', {}).get('codec')}, "
                f"Duration: {analysis_result.get('video', {}).get('duration')}s"
            )

            logger.info("Analysis Agent: Source video analysis completed successfully")

        except Exception as e:
            logger.error(f"Analysis Agent: Error analyzing source video: {str(e)}")
            state["error_message"] = f"Failed to analyze source video: {str(e)}"
            state["status"] = "failed"
            state["warnings"].append(f"Source analysis failed: {str(e)}")

        return state

    async def analyze_output_video(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze the output video file after encoding.

        Args:
            state: Current processing state

        Returns:
            Updated state with output video analysis
        """
        logger.info(f"Analysis Agent: Analyzing output video {state.get('output_path')}")

        state["current_step"] = "analyze_output"
        state["processing_log"].append(
            f"[{datetime.utcnow().isoformat()}] Analysis Agent: Starting output video analysis"
        )

        try:
            output_path = state.get("output_path")
            if not output_path:
                raise ValueError("Output path not provided")

            # Perform video analysis
            analysis_result = analyze_video(output_path, detailed=True)

            if "error" in analysis_result:
                raise Exception(analysis_result["error"])

            state["output_analysis"] = analysis_result
            state["processing_log"].append(
                f"[{datetime.utcnow().isoformat()}] Analysis Agent: Output analysis completed - "
                f"Resolution: {analysis_result.get('video', {}).get('resolution')}, "
                f"Codec: {analysis_result.get('video', {}).get('codec')}, "
                f"File Size: {analysis_result.get('file_size_mb')} MB"
            )

            logger.info("Analysis Agent: Output video analysis completed successfully")

        except Exception as e:
            logger.error(f"Analysis Agent: Error analyzing output video: {str(e)}")
            state["warnings"].append(f"Output analysis failed: {str(e)}")

        return state

    async def extract_metadata(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract detailed metadata from video.

        Args:
            state: Current processing state

        Returns:
            Updated state with extracted metadata
        """
        logger.info("Analysis Agent: Extracting video metadata")

        try:
            source_analysis = state.get("source_analysis", {})

            metadata = {
                "format": source_analysis.get("format", {}).get("format_name"),
                "duration": source_analysis.get("video", {}).get("duration"),
                "has_audio": source_analysis.get("audio") is not None,
                "has_video": source_analysis.get("video") is not None,
                "video_codec": source_analysis.get("video", {}).get("codec"),
                "audio_codec": source_analysis.get("audio", {}).get("codec") if source_analysis.get("audio") else None,
            }

            state["metadata"] = metadata
            state["processing_log"].append(
                f"[{datetime.utcnow().isoformat()}] Analysis Agent: Extracted metadata"
            )

        except Exception as e:
            logger.error(f"Analysis Agent: Error extracting metadata: {str(e)}")
            state["warnings"].append(f"Metadata extraction failed: {str(e)}")

        return state
