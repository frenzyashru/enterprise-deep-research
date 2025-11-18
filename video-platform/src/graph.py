"""LangGraph workflow for video processing pipeline."""

import logging
from typing import Dict, Any, Literal
from datetime import datetime
from langgraph.graph import START, END, StateGraph
from langchain_core.runnables import RunnableConfig

from .state import VideoProcessingState, VideoProcessingStateInput, VideoProcessingStateOutput
from .agents.master_agent import MasterVideoAgent
from .agents.analysis_agent import VideoAnalysisAgent
from .agents.encoding_agent import VideoEncodingAgent
from .agents.quality_agent import QualityAssuranceAgent

logger = logging.getLogger(__name__)


# Initialize agents
master_agent = MasterVideoAgent()
analysis_agent = VideoAnalysisAgent()
encoding_agent = VideoEncodingAgent()
quality_agent = QualityAssuranceAgent()


# Graph node functions

async def plan_processing_node(
    state: VideoProcessingState, config: RunnableConfig
) -> Dict[str, Any]:
    """
    Master planning node - creates the processing plan.
    """
    logger.info("Node: plan_processing")
    state_dict = state.dict() if hasattr(state, 'dict') else dict(state)
    updated_state = await master_agent.plan_processing(state_dict)
    return updated_state


async def analyze_source_node(
    state: VideoProcessingState, config: RunnableConfig
) -> Dict[str, Any]:
    """
    Source video analysis node.
    """
    logger.info("Node: analyze_source")
    state_dict = state.dict() if hasattr(state, 'dict') else dict(state)
    updated_state = await analysis_agent.analyze_source_video(state_dict)
    return updated_state


async def generate_thumbnail_node(
    state: VideoProcessingState, config: RunnableConfig
) -> Dict[str, Any]:
    """
    Thumbnail generation node.
    """
    logger.info("Node: generate_thumbnail")
    state_dict = state.dict() if hasattr(state, 'dict') else dict(state)

    # Only generate thumbnail if requested
    if state_dict.get("generate_thumbnail", True):
        updated_state = await encoding_agent.generate_thumbnail(state_dict)
    else:
        state_dict["processing_log"].append(
            f"[{datetime.utcnow().isoformat()}] Skipping thumbnail generation"
        )
        updated_state = state_dict

    return updated_state


async def optimize_settings_node(
    state: VideoProcessingState, config: RunnableConfig
) -> Dict[str, Any]:
    """
    Encoding settings optimization node.
    """
    logger.info("Node: optimize_settings")
    state_dict = state.dict() if hasattr(state, 'dict') else dict(state)
    updated_state = await encoding_agent.optimize_settings(state_dict)
    return updated_state


async def encode_video_node(
    state: VideoProcessingState, config: RunnableConfig
) -> Dict[str, Any]:
    """
    Video encoding node.
    """
    logger.info("Node: encode_video")
    state_dict = state.dict() if hasattr(state, 'dict') else dict(state)
    updated_state = await encoding_agent.encode(state_dict)
    return updated_state


async def analyze_output_node(
    state: VideoProcessingState, config: RunnableConfig
) -> Dict[str, Any]:
    """
    Output video analysis node.
    """
    logger.info("Node: analyze_output")
    state_dict = state.dict() if hasattr(state, 'dict') else dict(state)
    updated_state = await analysis_agent.analyze_output_video(state_dict)
    return updated_state


async def quality_check_node(
    state: VideoProcessingState, config: RunnableConfig
) -> Dict[str, Any]:
    """
    Quality assurance node.
    """
    logger.info("Node: quality_check")
    state_dict = state.dict() if hasattr(state, 'dict') else dict(state)

    # Perform quality check if requested
    if state_dict.get("perform_quality_analysis", True):
        updated_state = await quality_agent.perform_quality_check(state_dict)
        updated_state = await quality_agent.validate_output(updated_state)
    else:
        state_dict["processing_log"].append(
            f"[{datetime.utcnow().isoformat()}] Skipping quality analysis"
        )
        updated_state = state_dict

    return updated_state


async def generate_recommendations_node(
    state: VideoProcessingState, config: RunnableConfig
) -> Dict[str, Any]:
    """
    AI recommendations generation node.
    """
    logger.info("Node: generate_recommendations")
    state_dict = state.dict() if hasattr(state, 'dict') else dict(state)

    if state_dict.get("ai_enhancement_enabled", False):
        updated_state = await master_agent.generate_recommendations(state_dict)
    else:
        state_dict["processing_log"].append(
            f"[{datetime.utcnow().isoformat()}] AI recommendations disabled"
        )
        updated_state = state_dict

    return updated_state


async def finalize_node(
    state: VideoProcessingState, config: RunnableConfig
) -> Dict[str, Any]:
    """
    Finalization node - prepares final output.
    """
    logger.info("Node: finalize")
    state_dict = state.dict() if hasattr(state, 'dict') else dict(state)
    updated_state = await master_agent.finalize_processing(state_dict)
    return updated_state


# Routing functions

def route_after_analysis(state: VideoProcessingState) -> Literal["generate_thumbnail", "optimize_settings"]:
    """
    Route after source analysis based on configuration.
    """
    state_dict = state.dict() if hasattr(state, 'dict') else dict(state)

    # Check if there's an error
    if state_dict.get("status") == "failed":
        return END

    # Generate thumbnail first if requested
    if state_dict.get("generate_thumbnail", True):
        return "generate_thumbnail"
    else:
        return "optimize_settings"


def route_after_thumbnail(state: VideoProcessingState) -> Literal["optimize_settings"]:
    """
    Route after thumbnail generation.
    """
    return "optimize_settings"


def route_after_encoding(state: VideoProcessingState) -> Literal["analyze_output", "finalize"]:
    """
    Route after encoding based on status.
    """
    state_dict = state.dict() if hasattr(state, 'dict') else dict(state)

    # Check if encoding failed
    if state_dict.get("status") == "failed":
        return "finalize"

    return "analyze_output"


def route_after_quality(state: VideoProcessingState) -> Literal["generate_recommendations", "finalize"]:
    """
    Route after quality check.
    """
    state_dict = state.dict() if hasattr(state, 'dict') else dict(state)

    # Generate recommendations if AI is enabled
    if state_dict.get("ai_enhancement_enabled", False):
        return "generate_recommendations"
    else:
        return "finalize"


# Build the graph

def create_video_processing_graph():
    """
    Create the video processing workflow graph.

    Similar to EDR's graph structure, this creates a StateGraph with:
    1. Master planning
    2. Specialized agent nodes
    3. Conditional routing
    4. State management
    """

    # Create the graph
    workflow = StateGraph(VideoProcessingState)

    # Add nodes
    workflow.add_node("plan_processing", plan_processing_node)
    workflow.add_node("analyze_source", analyze_source_node)
    workflow.add_node("generate_thumbnail", generate_thumbnail_node)
    workflow.add_node("optimize_settings", optimize_settings_node)
    workflow.add_node("encode_video", encode_video_node)
    workflow.add_node("analyze_output", analyze_output_node)
    workflow.add_node("quality_check", quality_check_node)
    workflow.add_node("generate_recommendations", generate_recommendations_node)
    workflow.add_node("finalize", finalize_node)

    # Add edges
    workflow.add_edge(START, "plan_processing")
    workflow.add_edge("plan_processing", "analyze_source")

    # Conditional routing after source analysis
    workflow.add_conditional_edges(
        "analyze_source",
        route_after_analysis,
        {
            "generate_thumbnail": "generate_thumbnail",
            "optimize_settings": "optimize_settings",
        }
    )

    workflow.add_conditional_edges(
        "generate_thumbnail",
        route_after_thumbnail,
        {
            "optimize_settings": "optimize_settings",
        }
    )

    workflow.add_edge("optimize_settings", "encode_video")

    # Conditional routing after encoding
    workflow.add_conditional_edges(
        "encode_video",
        route_after_encoding,
        {
            "analyze_output": "analyze_output",
            "finalize": "finalize",
        }
    )

    workflow.add_edge("analyze_output", "quality_check")

    # Conditional routing after quality check
    workflow.add_conditional_edges(
        "quality_check",
        route_after_quality,
        {
            "generate_recommendations": "generate_recommendations",
            "finalize": "finalize",
        }
    )

    workflow.add_edge("generate_recommendations", "finalize")
    workflow.add_edge("finalize", END)

    # Compile the graph
    app = workflow.compile()

    logger.info("Video processing graph created successfully")
    return app


# Create the graph instance
video_processing_graph = create_video_processing_graph()


# Helper function to run the graph

async def process_video(
    job_id: str,
    video_id: str,
    source_path: str,
    **kwargs
) -> VideoProcessingStateOutput:
    """
    Process a video through the complete workflow.

    Args:
        job_id: Unique job identifier
        video_id: Video identifier
        source_path: Path to source video
        **kwargs: Additional configuration options

    Returns:
        VideoProcessingStateOutput with processing results
    """
    # Create initial state
    initial_state = VideoProcessingStateInput(
        job_id=job_id,
        video_id=video_id,
        source_path=source_path,
        **kwargs
    )

    logger.info(f"Starting video processing for job {job_id}")

    # Run the graph
    final_state = await video_processing_graph.ainvoke(initial_state.dict())

    # Convert to output format
    output = VideoProcessingStateOutput(**final_state)

    logger.info(f"Video processing completed for job {job_id}")
    return output
