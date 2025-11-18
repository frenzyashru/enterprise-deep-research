"""Video processing platform core module."""

from .graph import video_processing_graph, process_video
from .configuration import Configuration

__version__ = "1.0.0"

__all__ = [
    "video_processing_graph",
    "process_video",
    "Configuration",
]
