// src/App.jsx
import React, { useState } from 'react';
import Header from './components/Header';
import ImageDetection from './components/ImageDetection';
import VideoDetection from './components/VideoDetection';
import LiveSocketDetection from './components/LiveSocketDetection';
import About from './components/About';
import './App.css';

function App() {
  const [activeTab, setActiveTab] = useState('image');

  return (
    <div className="App">
      <Header />
      
      <div className="tabs-container">
        <div className="tabs">
          <button
            className={`tab ${activeTab === 'image' ? 'active' : ''}`}
            onClick={() => setActiveTab('image')}
          >
            📸 Image Detection
          </button>
          <button
            className={`tab ${activeTab === 'video' ? 'active' : ''}`}
            onClick={() => setActiveTab('video')}
          >
            📹 Video Detection
          </button>
          <button
            className={`tab ${activeTab === 'live' ? 'active' : ''}`}
            onClick={() => setActiveTab('live')}
          >
            📷 Live
          </button>

          <button
            className={`tab ${activeTab === 'about' ? 'active' : ''}`}
            onClick={() => setActiveTab('about')}
          >
            ℹ️ About
          </button>
        </div>

        <div className="tab-content">
          {activeTab === 'image' && <ImageDetection />}
          {activeTab === 'video' && <VideoDetection />}
          {activeTab === 'live' && <LiveSocketDetection />}
          {activeTab === 'about' && <About />}
        </div>
      </div>

      <footer className="app-footer">
        <p><strong>🎭 Emotion Detection System</strong></p>
        <p className="footer-small">Powered by ResNet-34 | FER-2013 Dataset</p>
      </footer>
    </div>
  );
}

export default App;
