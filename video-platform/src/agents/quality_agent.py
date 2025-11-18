"""Quality Assurance Agent - Validates video quality and performance."""

import logging
from typing import Dict, Any
from datetime import datetime
from ..tools.video_tools import compare_quality

logger = logging.getLogger(__name__)


class QualityAssuranceAgent:
    """
    Specialized agent for quality assurance and validation.
    Compares source and encoded videos, generates quality reports.
    """

    def __init__(self):
        self.name = "quality_assurance_agent"

    async def perform_quality_check(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform comprehensive quality check on encoded video.

        Args:
            state: Current processing state

        Returns:
            Updated state with quality metrics
        """
        logger.info("Quality Agent: Performing quality check")

        state["status"] = "quality_check"
        state["current_step"] = "quality_check"
        state["progress"] = 70.0
        state["processing_log"].append(
            f"[{datetime.utcnow().isoformat()}] Quality Agent: Starting quality analysis"
        )

        try:
            source_path = state.get("source_path")
            output_path = state.get("output_path")

            if not output_path:
                raise ValueError("Output path not available for quality check")

            # Compare quality between source and encoded video
            comparison = compare_quality(source_path, output_path)

            if "error" in comparison:
                raise Exception(comparison["error"])

            state["quality_metrics"] = comparison
            state["progress"] = 90.0

            # Generate quality summary
            quality_summary = self._generate_quality_summary(comparison)
            state["quality_summary"] = quality_summary

            state["processing_log"].append(
                f"[{datetime.utcnow().isoformat()}] Quality Agent: Quality check completed - "
                f"Size reduction: {comparison.get('size_reduction_percent')}%, "
                f"Bitrate reduction: {comparison.get('bitrate_reduction_percent')}%"
            )

            logger.info("Quality Agent: Quality check completed successfully")

        except Exception as e:
            logger.error(f"Quality Agent: Error during quality check: {str(e)}")
            state["warnings"].append(f"Quality check failed: {str(e)}")

        return state

    def _generate_quality_summary(self, comparison: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a quality summary from comparison metrics.

        Args:
            comparison: Quality comparison data

        Returns:
            Quality summary dictionary
        """
        source = comparison.get("source", {})
        encoded = comparison.get("encoded", {})
        size_reduction = comparison.get("size_reduction_percent", 0)
        bitrate_reduction = comparison.get("bitrate_reduction_percent", 0)

        # Determine quality grade
        if size_reduction > 50 and size_reduction < 70:
            grade = "Excellent"
            message = "Optimal balance between quality and file size"
        elif size_reduction > 30:
            grade = "Good"
            message = "Good compression with acceptable quality"
        elif size_reduction > 10:
            grade = "Fair"
            message = "Moderate compression achieved"
        else:
            grade = "Poor"
            message = "Low compression, consider adjusting settings"

        summary = {
            "grade": grade,
            "message": message,
            "metrics": {
                "size_reduction_percent": size_reduction,
                "bitrate_reduction_percent": bitrate_reduction,
                "source_size_mb": source.get("file_size_mb"),
                "encoded_size_mb": encoded.get("file_size_mb"),
                "source_bitrate": source.get("format", {}).get("bitrate"),
                "encoded_bitrate": encoded.get("format", {}).get("bitrate"),
            }
        }

        return summary

    async def validate_output(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate the output video meets minimum requirements.

        Args:
            state: Current processing state

        Returns:
            Updated state with validation results
        """
        logger.info("Quality Agent: Validating output video")

        state["processing_log"].append(
            f"[{datetime.utcnow().isoformat()}] Quality Agent: Validating output"
        )

        try:
            output_analysis = state.get("output_analysis", {})
            validation_issues = []

            # Check video stream exists
            if not output_analysis.get("video"):
                validation_issues.append("No video stream found in output")

            # Check file size is reasonable
            file_size_mb = output_analysis.get("file_size_mb", 0)
            if file_size_mb == 0:
                validation_issues.append("Output file is empty")
            elif file_size_mb < 0.01:
                validation_issues.append("Output file is suspiciously small")

            # Check duration matches source (within tolerance)
            source_duration = state.get("source_analysis", {}).get("video", {}).get("duration", 0)
            output_duration = output_analysis.get("video", {}).get("duration", 0)

            if abs(source_duration - output_duration) > 1.0:  # 1 second tolerance
                validation_issues.append(
                    f"Duration mismatch: source={source_duration}s, output={output_duration}s"
                )

            # Store validation results
            state["validation_passed"] = len(validation_issues) == 0
            state["validation_issues"] = validation_issues

            if validation_issues:
                state["warnings"].extend(validation_issues)
                state["processing_log"].append(
                    f"[{datetime.utcnow().isoformat()}] Quality Agent: "
                    f"Validation found {len(validation_issues)} issues"
                )
            else:
                state["processing_log"].append(
                    f"[{datetime.utcnow().isoformat()}] Quality Agent: "
                    f"Validation passed - output meets all requirements"
                )

            logger.info(
                f"Quality Agent: Validation completed - "
                f"Passed: {state['validation_passed']}, "
                f"Issues: {len(validation_issues)}"
            )

        except Exception as e:
            logger.error(f"Quality Agent: Error during validation: {str(e)}")
            state["warnings"].append(f"Validation error: {str(e)}")

        return state

    async def generate_report(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a comprehensive quality report.

        Args:
            state: Current processing state

        Returns:
            Updated state with quality report
        """
        logger.info("Quality Agent: Generating quality report")

        try:
            report = {
                "job_id": state.get("job_id"),
                "video_id": state.get("video_id"),
                "timestamp": datetime.utcnow().isoformat(),
                "quality_summary": state.get("quality_summary", {}),
                "validation": {
                    "passed": state.get("validation_passed", False),
                    "issues": state.get("validation_issues", [])
                },
                "metrics": state.get("quality_metrics", {}),
                "recommendations": state.get("optimization_suggestions", [])
            }

            state["quality_report"] = report
            state["processing_log"].append(
                f"[{datetime.utcnow().isoformat()}] Quality Agent: Generated quality report"
            )

            logger.info("Quality Agent: Quality report generated successfully")

        except Exception as e:
            logger.error(f"Quality Agent: Error generating report: {str(e)}")
            state["warnings"].append(f"Report generation failed: {str(e)}")

        return state
