# Video Processing Platform

A multi-agent video coding platform built using the same architectural principles as Enterprise Deep Research (EDR).

## Architecture

This platform demonstrates the EDR architecture applied to video processing:

### Multi-Agent System
- **Master Video Agent**: Orchestrates the entire workflow and planning
- **Analysis Agent**: Analyzes video properties and metadata
- **Encoding Agent**: Handles video encoding and transcoding
- **Quality Agent**: Performs quality assurance and validation

### LangGraph Workflow
The video processing pipeline is implemented as a LangGraph StateGraph with:
- State management for tracking processing progress
- Conditional routing based on processing status
- Real-time progress tracking and streaming
- Error handling and recovery

### Key Components
```
video-platform/
├── src/
│   ├── agents/          # Specialized agents
│   ├── tools/           # Video processing tools
│   ├── graph.py         # LangGraph workflow
│   ├── state.py         # State management
│   └── configuration.py # Configuration
├── services/            # Business logic
│   ├── video_processing.py
│   └── storage.py
├── routers/             # FastAPI endpoints
│   └── video_processing.py
├── models/              # Data models
│   └── video_processing.py
├── video-frontend/      # React frontend
└── video_app.py        # Main application
```

## Features

### Video Processing
- Multi-format support (MP4, WebM, AVI, MOV, MKV)
- Multiple codec support (H.264, H.265, VP9, AV1)
- Quality presets (Low, Medium, High, Ultra)
- Custom resolution and bitrate settings
- Thumbnail generation
- Quality analysis and comparison

### AI Enhancement (Optional)
- AI-powered video analysis
- Optimization recommendations
- Quality assessment

### Real-Time Monitoring
- Progress tracking
- Server-sent events for real-time updates
- Job status management
- Processing logs

## Prerequisites

- Python 3.11+
- Node.js 20.9.0+ (for frontend)
- FFmpeg (for video processing)

### Installing FFmpeg

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

**Windows:**
Download from [ffmpeg.org](https://ffmpeg.org/download.html)

## Installation

### Backend Setup

```bash
# Navigate to platform directory
cd video-platform

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.sample .env
# Edit .env with your settings
```

### Frontend Setup

```bash
# Navigate to frontend directory
cd video-frontend

# Install dependencies
npm install
```

## Configuration

Edit `.env` file with your settings:

```env
# LLM Configuration (optional for AI features)
LLM_PROVIDER=openai
LLM_MODEL=gpt-4
OPENAI_API_KEY=your-key-here

# Video Processing
VIDEO_BACKEND=ffmpeg
MAX_VIDEO_SIZE_MB=500
MAX_CONCURRENT_JOBS=3

# Storage
UPLOAD_DIR=./uploads
OUTPUT_DIR=./outputs
THUMBNAIL_DIR=./thumbnails
```

## Running the Application

### Backend

```bash
# From video-platform directory
python video_app.py

# Or with uvicorn
uvicorn video_app:app --host 0.0.0.0 --port 8001 --reload
```

Backend runs at: http://localhost:8001

### Frontend

```bash
# From video-frontend directory
npm start
```

Frontend runs at: http://localhost:3000

## API Endpoints

### Video Processing

- `POST /api/video/upload` - Upload a video file
- `POST /api/video/process` - Submit processing job
- `GET /api/video/status/{job_id}` - Get job status
- `GET /api/video/jobs` - List all jobs
- `GET /api/video/download/{job_id}` - Download processed video
- `GET /api/video/thumbnail/{job_id}` - Get thumbnail
- `GET /api/video/stream/{job_id}` - Stream progress (SSE)
- `DELETE /api/video/job/{job_id}` - Cancel job

### System

- `GET /` - API information
- `GET /health` - Health check
- `GET /docs` - Interactive API documentation

## Usage Example

### Python Client

```python
import requests

# Upload video
files = {'file': open('video.mp4', 'rb')}
upload_response = requests.post('http://localhost:8001/api/video/upload', files=files)
video_data = upload_response.json()

# Process video
process_data = {
    'video_id': video_data['video_id'],
    'source_path': video_data['file_path'],
    'output_format': 'mp4',
    'target_codec': 'h264',
    'quality': 'high',
    'generate_thumbnail': True,
    'perform_quality_analysis': True
}
process_response = requests.post('http://localhost:8001/api/video/process', data=process_data)
job = process_response.json()

# Check status
status = requests.get(f'http://localhost:8001/api/video/status/{job["job_id"]}')
print(status.json())
```

### cURL Examples

```bash
# Upload video
curl -X POST http://localhost:8001/api/video/upload \
  -F "file=@video.mp4"

# Process video
curl -X POST http://localhost:8001/api/video/process \
  -F "video_id=video-id-here" \
  -F "source_path=/path/to/video.mp4" \
  -F "output_format=mp4" \
  -F "target_codec=h264" \
  -F "quality=high"

# Get status
curl http://localhost:8001/api/video/status/job-id-here

# Download result
curl -O http://localhost:8001/api/video/download/job-id-here
```

## Architecture Principles from EDR

This platform applies EDR's key architectural patterns:

1. **Multi-Agent Architecture**
   - Specialized agents for different tasks
   - Clear separation of concerns
   - Agent collaboration through state

2. **LangGraph Workflows**
   - State-based workflow management
   - Conditional routing
   - Error handling and recovery

3. **Tool Registry Pattern**
   - Extensible tool system
   - Tool discovery and registration
   - Standardized tool interfaces

4. **FastAPI Backend**
   - RESTful API design
   - Router-based organization
   - Async/await support

5. **Real-Time Streaming**
   - Server-sent events
   - Progress tracking
   - Live updates

6. **Modular Design**
   - Clean separation of layers
   - Reusable components
   - Easy to extend

## Quality Presets

| Preset | Video Bitrate | Audio Bitrate | CRF | Use Case |
|--------|--------------|---------------|-----|----------|
| Low    | 500k         | 64k           | 28  | Small file size |
| Medium | 1500k        | 128k          | 23  | Balanced |
| High   | 3000k        | 192k          | 20  | High quality |
| Ultra  | 6000k        | 256k          | 18  | Best quality |

## Supported Codecs

- **H.264 (libx264)**: Best compatibility, widely supported
- **H.265 (libx265)**: Better compression, newer devices
- **VP9 (libvpx-vp9)**: Open source, web-optimized
- **AV1 (libaom-av1)**: Next-gen codec, best compression

## Development

### Running Tests

```bash
# Backend tests
pytest tests/

# Frontend tests
cd video-frontend && npm test
```

### Code Quality

```bash
# Format code
black src/ services/ routers/

# Type checking
mypy src/ services/

# Linting
flake8 src/ services/ routers/
```

## Troubleshooting

### FFmpeg not found
Make sure FFmpeg is installed and in your PATH:
```bash
ffmpeg -version
```

### Port already in use
Change the port in `video_app.py`:
```python
uvicorn.run("video_app:app", port=8002)  # Use different port
```

### Memory issues
Reduce `MAX_CONCURRENT_JOBS` in `.env` file

## License

Apache 2.0

## Acknowledgments

Built using the architectural principles from [Enterprise Deep Research](https://github.com/SalesforceAIResearch/enterprise-deep-research):
- LangGraph for workflow orchestration
- FastAPI for backend
- React for frontend
- Multi-agent architecture pattern
