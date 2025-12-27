import React, { useRef, useState, useEffect } from 'react';
import { detectImageEmotion } from '../services/api';

const LiveDetection = ({ fps = 5 }) => {
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const [running, setRunning] = useState(false);
  const [preview, setPreview] = useState(null);
  const intervalMs = Math.max(100, Math.round(1000 / fps));
  const streamRef = useRef(null);
  const loopRef = useRef(null);

  useEffect(() => {
    // Start camera on mount
    const startCamera = async () => {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
        streamRef.current = stream;
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
          await videoRef.current.play();
        }
      } catch (err) {
        console.error('Could not access camera', err);
      }
    };

    startCamera();

    return () => {
      // stop camera on unmount
      if (streamRef.current) {
        streamRef.current.getTracks().forEach((t) => t.stop());
      }
      if (loopRef.current) clearInterval(loopRef.current);
    };
  }, []);

  useEffect(() => {
    // Start/stop capture loop
    if (running) {
      loopRef.current = setInterval(async () => {
        const video = videoRef.current;
        const canvas = canvasRef.current;
        if (!video || !canvas) return;

        const w = 320;
        const h = Math.round((video.videoHeight || 240) / (video.videoWidth || 320) * w) || 240;
        canvas.width = w;
        canvas.height = h;
        const ctx = canvas.getContext('2d');
        try {
          ctx.drawImage(video, 0, 0, w, h);
        } catch (e) {
          return;
        }

        // send as jpeg blob
        canvas.toBlob(async (blob) => {
          if (!blob) return;
          try {
            const file = new File([blob], 'frame.jpg', { type: 'image/jpeg' });
            const response = await detectImageEmotion(file);
            if (response && response.result_image) {
              setPreview(response.result_image);
            }
          } catch (err) {
            // quietly ignore errors to keep loop running
            // console.error('Live frame error', err);
          }
        }, 'image/jpeg', 0.6);

      }, intervalMs);
    } else {
      if (loopRef.current) {
        clearInterval(loopRef.current);
        loopRef.current = null;
      }
    }

    return () => {
      if (loopRef.current) clearInterval(loopRef.current);
    };
  }, [running, intervalMs]);

  return (
    <div className="live-detection">
      <div className="instructions">
        <h3>📷 Live Webcam Detection</h3>
        <p>Start your webcam and click <strong>Start Live Detection</strong>. Frames are sent to the backend periodically and overlays are shown below.</p>
      </div>

      <div className="live-grid">
        <div className="camera-col">
          <video ref={videoRef} className="preview-video" playsInline muted />
          <div style={{ marginTop: 12 }}>
            <button className="detect-btn primary" onClick={() => setRunning((r) => !r)}>
              {running ? '⏸ Stop Live Detection' : '▶️ Start Live Detection'}
            </button>
          </div>
        </div>

        <div className="result-col">
          <h4>Live Overlay</h4>
          {preview ? (
            <img src={preview} alt="Live overlay" className="result-image" />
          ) : (
            <div className="result-item">
              <p>No overlay yet — start live detection to see results.</p>
            </div>
          )}
        </div>
      </div>

      <canvas ref={canvasRef} style={{ display: 'none' }} />
    </div>
  );
};

export default LiveDetection;
