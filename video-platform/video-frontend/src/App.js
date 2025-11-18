import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './App.css';

const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:8001';

function App() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploadedVideo, setUploadedVideo] = useState(null);
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(false);
  const [processingConfig, setProcessingConfig] = useState({
    outputFormat: 'mp4',
    targetCodec: 'h264',
    quality: 'medium',
    generateThumbnail: true,
    performQualityAnalysis: true,
  });

  useEffect(() => {
    loadJobs();
    const interval = setInterval(loadJobs, 3000);
    return () => clearInterval(interval);
  }, []);

  const loadJobs = async () => {
    try {
      const response = await axios.get(`${API_BASE}/api/video/jobs`);
      setJobs(response.data);
    } catch (error) {
      console.error('Error loading jobs:', error);
    }
  };

  const handleFileSelect = (event) => {
    setSelectedFile(event.target.files[0]);
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      alert('Please select a file first');
      return;
    }

    setLoading(true);
    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
      const response = await axios.post(`${API_BASE}/api/video/upload`, formData);
      setUploadedVideo(response.data);
      alert('Video uploaded successfully!');
    } catch (error) {
      console.error('Error uploading video:', error);
      alert('Error uploading video');
    } finally {
      setLoading(false);
    }
  };

  const handleProcess = async () => {
    if (!uploadedVideo) {
      alert('Please upload a video first');
      return;
    }

    setLoading(true);
    const formData = new FormData();
    formData.append('video_id', uploadedVideo.video_id);
    formData.append('source_path', uploadedVideo.file_path);
    formData.append('output_format', processingConfig.outputFormat);
    formData.append('target_codec', processingConfig.targetCodec);
    formData.append('quality', processingConfig.quality);
    formData.append('generate_thumbnail', processingConfig.generateThumbnail);
    formData.append('perform_quality_analysis', processingConfig.performQualityAnalysis);

    try {
      const response = await axios.post(`${API_BASE}/api/video/process`, formData);
      alert(`Processing job submitted! Job ID: ${response.data.job_id}`);
      loadJobs();
    } catch (error) {
      console.error('Error processing video:', error);
      alert('Error processing video');
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status) => {
    const colors = {
      pending: 'bg-yellow-100 text-yellow-800',
      analyzing: 'bg-blue-100 text-blue-800',
      encoding: 'bg-indigo-100 text-indigo-800',
      quality_check: 'bg-purple-100 text-purple-800',
      completed: 'bg-green-100 text-green-800',
      failed: 'bg-red-100 text-red-800',
    };
    return colors[status] || 'bg-gray-100 text-gray-800';
  };

  return (
    <div className="App min-h-screen bg-gray-50">
      <div className="container mx-auto px-4 py-8">
        <header className="mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">
            Video Processing Platform
          </h1>
          <p className="text-gray-600">
            Multi-agent video encoding with AI-powered optimization
          </p>
        </header>

        {/* Upload Section */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-8">
          <h2 className="text-2xl font-semibold mb-4">Upload Video</h2>
          <div className="space-y-4">
            <input
              type="file"
              accept="video/*"
              onChange={handleFileSelect}
              className="block w-full text-sm text-gray-500
                file:mr-4 file:py-2 file:px-4
                file:rounded-md file:border-0
                file:text-sm file:font-semibold
                file:bg-blue-50 file:text-blue-700
                hover:file:bg-blue-100"
            />
            {selectedFile && (
              <div className="text-sm text-gray-600">
                Selected: {selectedFile.name} ({(selectedFile.size / 1024 / 1024).toFixed(2)} MB)
              </div>
            )}
            <button
              onClick={handleUpload}
              disabled={!selectedFile || loading}
              className="bg-blue-600 text-white px-6 py-2 rounded-md hover:bg-blue-700 disabled:bg-gray-400"
            >
              {loading ? 'Uploading...' : 'Upload Video'}
            </button>
          </div>
        </div>

        {/* Processing Configuration */}
        {uploadedVideo && (
          <div className="bg-white rounded-lg shadow-md p-6 mb-8">
            <h2 className="text-2xl font-semibold mb-4">Processing Configuration</h2>
            <div className="grid grid-cols-2 gap-4 mb-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Output Format
                </label>
                <select
                  value={processingConfig.outputFormat}
                  onChange={(e) => setProcessingConfig({...processingConfig, outputFormat: e.target.value})}
                  className="w-full border border-gray-300 rounded-md px-3 py-2"
                >
                  <option value="mp4">MP4</option>
                  <option value="webm">WebM</option>
                  <option value="avi">AVI</option>
                  <option value="mov">MOV</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Codec
                </label>
                <select
                  value={processingConfig.targetCodec}
                  onChange={(e) => setProcessingConfig({...processingConfig, targetCodec: e.target.value})}
                  className="w-full border border-gray-300 rounded-md px-3 py-2"
                >
                  <option value="h264">H.264</option>
                  <option value="h265">H.265</option>
                  <option value="vp9">VP9</option>
                  <option value="av1">AV1</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Quality
                </label>
                <select
                  value={processingConfig.quality}
                  onChange={(e) => setProcessingConfig({...processingConfig, quality: e.target.value})}
                  className="w-full border border-gray-300 rounded-md px-3 py-2"
                >
                  <option value="low">Low</option>
                  <option value="medium">Medium</option>
                  <option value="high">High</option>
                  <option value="ultra">Ultra</option>
                </select>
              </div>
            </div>
            <button
              onClick={handleProcess}
              disabled={loading}
              className="bg-green-600 text-white px-6 py-2 rounded-md hover:bg-green-700 disabled:bg-gray-400"
            >
              {loading ? 'Submitting...' : 'Start Processing'}
            </button>
          </div>
        )}

        {/* Jobs List */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-2xl font-semibold mb-4">Processing Jobs</h2>
          {jobs.length === 0 ? (
            <p className="text-gray-500">No jobs yet</p>
          ) : (
            <div className="space-y-4">
              {jobs.map((job) => (
                <div key={job.job_id} className="border border-gray-200 rounded-lg p-4">
                  <div className="flex justify-between items-start mb-2">
                    <div>
                      <div className="font-medium text-gray-900">
                        Video ID: {job.video_id.substring(0, 8)}...
                      </div>
                      <div className="text-sm text-gray-500">
                        Job ID: {job.job_id.substring(0, 8)}...
                      </div>
                    </div>
                    <span className={`px-3 py-1 rounded-full text-xs font-semibold ${getStatusColor(job.status)}`}>
                      {job.status}
                    </span>
                  </div>
                  <div className="mb-2">
                    <div className="flex justify-between text-sm text-gray-600 mb-1">
                      <span>{job.current_step}</span>
                      <span>{job.progress.toFixed(1)}%</span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-2">
                      <div
                        className="bg-blue-600 h-2 rounded-full transition-all"
                        style={{ width: `${job.progress}%` }}
                      />
                    </div>
                  </div>
                  {job.status === 'completed' && job.output_path && (
                    <div className="mt-3 flex gap-2">
                      <a
                        href={`${API_BASE}/api/video/download/${job.job_id}`}
                        className="text-sm bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700"
                        download
                      >
                        Download Video
                      </a>
                      {job.thumbnail_path && (
                        <a
                          href={`${API_BASE}/api/video/thumbnail/${job.job_id}`}
                          className="text-sm bg-gray-600 text-white px-4 py-2 rounded-md hover:bg-gray-700"
                          download
                        >
                          Download Thumbnail
                        </a>
                      )}
                    </div>
                  )}
                  {job.error_message && (
                    <div className="mt-2 text-sm text-red-600">
                      Error: {job.error_message}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;
