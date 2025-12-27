import React, { useRef, useState, useEffect } from 'react';
import io from 'socket.io-client';

const SOCKET_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';

const LiveSocketDetection = ({ fps = 10 }) => {
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const socketRef = useRef(null);
  const [running, setRunning] = useState(false);
  const [preview, setPreview] = useState(null);
  const [serverLatency, setServerLatency] = useState(null);
  const [effectiveFps, setEffectiveFps] = useState(null);
  const loopRef = useRef(null);
  const waitingRef = useRef(false);
  const lastFrameTimeRef = useRef(null);

  useEffect(() => {
    // init socket
    try {
      socketRef.current = io(SOCKET_URL, { transports: ['websocket'] });
      socketRef.current.on('connect', () => console.log('[socket] connected'));
      socketRef.current.on('disconnect', () => console.log('[socket] disconnected'));
      socketRef.current.on('frame_result', (msg) => {
        // clear waiting flag so next frame can be sent
        waitingRef.current = false;
        if (msg) {
          if (msg.latency_ms) {
            setServerLatency(Math.round(msg.latency_ms));
          }
          // compute effective fps based on arrival times
          const now = Date.now();
          const last = lastFrameTimeRef.current;
          if (last) {
            const dt = now - last;
            if (dt > 0) {
              setEffectiveFps((1000 / dt).toFixed(1));
            }
          }
          lastFrameTimeRef.current = now;
          if (msg.success && msg.result_image) {
            setPreview(msg.result_image);
          }
        }
      });
    } catch (e) {
      console.error('Socket init error', e);
    }

    // start camera
    (async () => {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
          await videoRef.current.play();
        }
      } catch (err) {
        console.error('Could not access camera', err);
      }
    })();

    return () => {
      if (socketRef.current) socketRef.current.disconnect();
      if (videoRef.current && videoRef.current.srcObject) {
        videoRef.current.srcObject.getTracks().forEach(t => t.stop());
      }
      if (loopRef.current) clearInterval(loopRef.current);
    };
  }, []);

  useEffect(() => {
    if (!socketRef.current) return;
    const socket = socketRef.current;
    const intervalMs = Math.max(50, Math.round(1000 / fps));

    if (running) {
      loopRef.current = setInterval(() => {
        const video = videoRef.current;
        const canvas = canvasRef.current;
        if (!video || !canvas) return;
        const socketConnected = socket && socket.connected;
        if (!socketConnected) return;
        // if previous frame not yet processed, skip sending (back-pressure)
        if (waitingRef.current) return;
        const w = 320;
        const h = Math.round((video.videoHeight || 240) / (video.videoWidth || 320) * w) || 240;
        canvas.width = w;
        canvas.height = h;
        const ctx = canvas.getContext('2d');
        try { ctx.drawImage(video, 0, 0, w, h); } catch (e) { return; }

        // send binary frame over socket
        canvas.toBlob((blob) => {
          if (!blob) return;
          // socket.io supports Binary/Blob
          try {
            waitingRef.current = true;
            socket.emit('frame', blob);
          } catch (err) {
            // fallback: read as arrayBuffer
            waitingRef.current = true;
            blob.arrayBuffer().then((buf) => socket.emit('frame', new Uint8Array(buf)));
          }
        }, 'image/jpeg', 0.6);

      }, intervalMs);
    } else {
      if (loopRef.current) {
        clearInterval(loopRef.current);
        loopRef.current = null;
      }
    }

    return () => { if (loopRef.current) clearInterval(loopRef.current); };
  }, [running, fps]);

  return (
    <div className="live-detection">
      <div className="instructions">
        <h3>⚡ Fast Live Detection (WebSocket)</h3>
        <p>Streaming frames via WebSocket for lower latency. Allow camera and click Start.</p>
      </div>

      <div className="live-grid">
        <div className="camera-col">
          <video ref={videoRef} className="preview-video" playsInline muted />
          <div style={{ marginTop: 12 }}>
            <button className="detect-btn primary" onClick={() => setRunning((r) => !r)}>
              {running ? '⏸ Stop Live' : '▶️ Start Live'}
            </button>
          </div>
        </div>

        <div className="result-col">
          <h4>Live Overlay</h4>
          <div style={{ display: 'flex', gap: 12, alignItems: 'center', marginBottom: 8 }}>
            <small style={{ color: '#4a5568' }}>Server latency:</small>
            <strong>{serverLatency ? `${serverLatency} ms` : '—'}</strong>
            <small style={{ color: '#4a5568', marginLeft: 12 }}>Effective FPS:</small>
            <strong>{effectiveFps ? `${effectiveFps}` : '—'}</strong>
          </div>
          {preview ? (
            <img src={preview} alt="Live overlay" className="result-image" />
          ) : (
            <div className="result-item">
              <p>No overlay yet — start live to see results.</p>
            </div>
          )}
        </div>
      </div>

      <canvas ref={canvasRef} style={{ display: 'none' }} />
    </div>
  );
};

export default LiveSocketDetection;
