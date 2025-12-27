// src/components/ImageDetection.jsx
import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { detectImageEmotion } from '../services/api';

const ImageDetection = () => {
  const [selectedImage, setSelectedImage] = useState(null);
  const [preview, setPreview] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const onDrop = useCallback((acceptedFiles) => {
    const file = acceptedFiles[0];
    if (file) {
      setSelectedImage(file);
      setPreview(URL.createObjectURL(file));
      setResult(null);
      setError(null);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.png', '.jpg', '.jpeg', '.bmp']
    },
    multiple: false
  });

  const handleDetect = async () => {
    if (!selectedImage) {
      setError('Please select an image first');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await detectImageEmotion(selectedImage);
      
      if (response.success) {
        setResult(response);
      } else {
        setError(response.message || 'Detection failed');
      }
    } catch (err) {
      setError('Error processing image. Please try again.');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setSelectedImage(null);
    setPreview(null);
    setResult(null);
    setError(null);
  };

  return (
    <div className="detection-container">
      <div className="instructions">
        <h3>📸 How to Use Image Detection:</h3>
        <ol>
          <li>Upload an image using drag-and-drop or click to browse</li>
          <li>Click the "🔍 Detect Emotion" button</li>
          <li>View results: emotion overlay, probability chart, and statistics</li>
        </ol>
        <p><strong>💡 Tips:</strong> Use clear frontal face images with good lighting for best results</p>
      </div>

      <div className="upload-section">
        <div className="upload-area">
          <div {...getRootProps()} className={`dropzone ${isDragActive ? 'active' : ''}`}>
            <input {...getInputProps()} />
            {preview ? (
              <div className="preview-container">
                <img src={preview} alt="Preview" className="preview-image" />
                <button onClick={handleReset} className="reset-btn">✕ Remove</button>
              </div>
            ) : (
              <div className="dropzone-content">
                <span className="upload-icon">📤</span>
                <p>Drag & drop an image here, or click to select</p>
                <p className="file-info">Supported: JPG, PNG, BMP</p>
              </div>
            )}
          </div>

          <button 
            onClick={handleDetect} 
            disabled={!selectedImage || loading}
            className="detect-btn primary"
          >
            {loading ? '⏳ Processing...' : '🔍 Detect Emotion'}
          </button>
        </div>

        {error && (
          <div className="error-message">
            ❌ {error}
          </div>
        )}

        {result && result.success && (
          <div className="results-section">
            <div className="result-grid">
              <div className="result-item">
                <h4>🎯 Result with Emotion Overlay</h4>
                <img src={result.result_image} alt="Result" className="result-image" />
              </div>

              <div className="result-item">
                <h4>📊 Emotion Probabilities</h4>
                <img src={result.chart_image} alt="Chart" className="result-image" />
              </div>
            </div>

            <div className="result-details">
              <h3>📝 Detection Results</h3>
              <div className="stats">
                <div className="stat-item">
                  <span className="stat-label">Detected Emotion:</span>
                  <span className="stat-value emotion">{result.emotion}</span>
                </div>
                <div className="stat-item">
                  <span className="stat-label">Confidence:</span>
                  <span className="stat-value">{result.confidence?.toFixed(1)}%</span>
                </div>
                <div className="stat-item">
                  <span className="stat-label">Faces Detected:</span>
                  <span className="stat-value">{result.num_faces}</span>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default ImageDetection;
