// src/components/Header.jsx
import React from 'react';

const Header = () => {
  return (
    <header className="header">
      <div className="header-content">
        <h1>🎭 Emotion Detection System</h1>
        <p className="header-subtitle">
          Powered by ResNet-34 Deep Learning | Trained on FER-2013 Dataset
        </p>
        <p className="header-description">
          🎯 Detect 7 emotions: <strong>Angry</strong>, <strong>Disgust</strong>, <strong>Fear</strong>, <strong>Happy</strong>, <strong>Neutral</strong>, <strong>Sad</strong>, <strong>Surprise</strong>
        </p>
      </div>
    </header>
  );
};

export default Header;
