// src/components/VideoDetection.jsx
import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { detectVideoEmotion, downloadVideo, isVideoAvailable } from '../services/api';

const VideoDetection = () => {
  const [selectedVideo, setSelectedVideo] = useState(null);
  const [preview, setPreview] = useState(null);
  const [loading, setLoading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [result, setResult] = useState(null);
  const [processedReady, setProcessedReady] = useState(false);
  const [checkingProcessed, setCheckingProcessed] = useState(false);
  const [pollError, setPollError] = useState(null);
  const [error, setError] = useState(null);

  const onDrop = useCallback((acceptedFiles) => {
    const file = acceptedFiles[0];
    if (file) {
      setSelectedVideo(file);
      setPreview(URL.createObjectURL(file));
      setResult(null);
      setError(null);
      setProgress(0);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'video/*': ['.mp4', '.avi', '.mov']
    },
    multiple: false
  });

  const handleProcess = async () => {
    if (!selectedVideo) {
      setError('Please select a video first');
      return;
    }

    setLoading(true);
    setError(null);
    setProgress(0);

    try {
      const response = await detectVideoEmotion(selectedVideo, (uploadProgress) => {
        setProgress(uploadProgress);
      });
      
      if (response.success) {
        setResult(response);
        setProgress(100);
        // Start polling for processed video availability
        if (response.output_filename) {
          setProcessedReady(false);
          setCheckingProcessed(true);
          setPollError(null);
          const maxAttempts = 20;
          let attempts = 0;

          const poll = async () => {
            attempts += 1;
            try {
              const ok = await isVideoAvailable(response.output_filename);
              if (ok) {
                setProcessedReady(true);
                setCheckingProcessed(false);
                return;
              }
            } catch (e) {
              // ignore and retry
            }
            if (attempts < maxAttempts) {
              setTimeout(poll, 1000);
            } else {
              setCheckingProcessed(false);
              setPollError('Processed video not available yet. Try refreshing later.');
            }
          };

          // Start first poll after short delay to give backend time to move file
          setTimeout(poll, 800);
        }
      } else {
        setError(response.message || 'Processing failed');
      }
    } catch (err) {
      setError('Error processing video. Please try again.');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = () => {
    if (result && result.output_filename) {
      downloadVideo(result.output_filename);
    }
  };

  const handleReset = () => {
    setSelectedVideo(null);
    setPreview(null);
    setResult(null);
    setError(null);
    setProgress(0);
  };

  return (
    <div className="detection-container">
      <div className="instructions">
        <h3>📹 How to Use Video Detection:</h3>
        <ol>
          <li>Upload a video file using drag-and-drop or click to browse</li>
          <li>Click the "🎬 Process Video" button</li>
          <li>Wait for processing (progress bar will show status)</li>
          <li>Download the processed video with emotion overlays</li>
        </ol>
        <p><strong>💡 Tips:</strong> Videos between 5-60 seconds work best. Longer videos take more time to process.</p>
      </div>

      <div className="upload-section">
        <div className="upload-area">
          <div {...getRootProps()} className={`dropzone ${isDragActive ? 'active' : ''}`}>
            <input {...getInputProps()} />
            {preview ? (
              <div className="preview-container">
                <video src={preview} controls className="preview-video" />
                <button onClick={handleReset} className="reset-btn">✕ Remove</button>
              </div>
            ) : (
              <div className="dropzone-content">
                <span className="upload-icon">📤</span>
                <p>Drag & drop a video here, or click to select</p>
                <p className="file-info">Supported: MP4, AVI, MOV</p>
              </div>
            )}
          </div>

          <button 
            onClick={handleProcess} 
            disabled={!selectedVideo || loading}
            className="detect-btn primary"
          >
            {loading ? '⏳ Processing...' : '🎬 Process Video'}
          </button>

          {loading && (
            <div className="progress-container">
              <div className="progress-bar">
                <div 
                  className="progress-fill" 
                  style={{ width: `${progress}%` }}
                ></div>
              </div>
              <span className="progress-text">{progress}%</span>
            </div>
          )}
        </div>

        {error && (
          <div className="error-message">
            ❌ {error}
          </div>
        )}

        {result && result.success && (
          <div className="results-section">
                <div className="result-actions">
                  <button onClick={handleDownload} className="download-btn">
                    📥 Download Processed Video
                  </button>
                </div>
                <div className="result-item fullwidth">
                  <h4>▶️ Processed Video</h4>
                  {checkingProcessed && (
                    <div className="processing-placeholder">
                      <div className="spinner" />
                      <p>Preparing processed video preview…</p>
                    </div>
                  )}

                  {pollError && (
                    <div className="error-message">❌ {pollError}</div>
                  )}

                  {processedReady && result.output_filename && (
                    <video
                      key={result.output_filename}
                      src={`${process.env.REACT_APP_API_URL || 'http://localhost:5000'}/api/video/${result.output_filename}`}
                      controls
                      className="processed-video"
                    >
                      Your browser does not support the video tag.
                    </video>
                  )}

                  {!checkingProcessed && !processedReady && !pollError && (
                    <p>Processed video not available for preview yet.</p>
                  )}
                </div>

            <div className="result-grid">
              <div className="result-item">
                <h4>📊 Emotion Statistics</h4>
                <img src={result.chart_image} alt="Statistics" className="result-image" />
              </div>

              <div className="result-item">
                <h4>📝 Analysis Results</h4>
                <div className="video-stats">
                  {result.dominant_emotion && (
                    <div className="stat-highlight">
                      <span className="stat-label">Dominant Emotion:</span>
                      <span className="stat-value emotion">{result.dominant_emotion}</span>
                    </div>
                  )}
                  <div className="result-text">
                    {result.result_text && (
                      <pre className="result-markdown">{result.result_text}</pre>
                    )}
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default VideoDetection;
