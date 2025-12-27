// src/components/About.jsx
import React, { useState, useEffect } from 'react';
import { healthCheck } from '../services/api';

const About = () => {
  const [health, setHealth] = useState(null);

  useEffect(() => {
    const fetchHealth = async () => {
      try {
        const data = await healthCheck();
        setHealth(data);
      } catch (error) {
        console.error('Failed to fetch health data:', error);
      }
    };
    fetchHealth();
  }, []);

  return (
    <div className="about-container">
      <h2>About This System</h2>
      <p>
        This emotion detection system uses deep learning to recognize human emotions from facial expressions.
      </p>

      <section className="about-section">
        <h3>🤖 Model Information</h3>
        <ul className="info-list">
          <li><strong>Architecture:</strong> ResNet-34 (Modified)</li>
          <li><strong>Training Dataset:</strong> FER-2013 (35,887 images)</li>
          <li><strong>Validation Accuracy:</strong> {health?.model_accuracy?.toFixed(2) || 'Loading...'}%</li>
          <li><strong>Number of Classes:</strong> 7 emotions</li>
          <li><strong>Input Size:</strong> 224x224 grayscale</li>
          <li><strong>Framework:</strong> PyTorch</li>
          <li><strong>Device:</strong> {health?.device || 'Loading...'}</li>
        </ul>
      </section>

      <section className="about-section">
        <h3>🎭 Detected Emotions</h3>
        <p>The system can detect <strong>7 different emotions</strong>:</p>
        <table className="emotion-table">
          <thead>
            <tr>
              <th>Emotion</th>
              <th>Color</th>
              <th>Description</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>😠 <strong>Angry</strong></td>
              <td><span className="color-box" style={{backgroundColor: '#ff0000'}}></span> Red</td>
              <td>Anger, frustration, annoyance</td>
            </tr>
            <tr>
              <td>🤢 <strong>Disgust</strong></td>
              <td><span className="color-box" style={{backgroundColor: '#800080'}}></span> Purple</td>
              <td>Disgust, revulsion, dislike</td>
            </tr>
            <tr>
              <td>😨 <strong>Fear</strong></td>
              <td><span className="color-box" style={{backgroundColor: '#ff00ff'}}></span> Magenta</td>
              <td>Fear, anxiety, worry</td>
            </tr>
            <tr>
              <td>😊 <strong>Happy</strong></td>
              <td><span className="color-box" style={{backgroundColor: '#00ff00'}}></span> Green</td>
              <td>Joy, happiness, contentment</td>
            </tr>
            <tr>
              <td>😐 <strong>Neutral</strong></td>
              <td><span className="color-box" style={{backgroundColor: '#a9a9a9'}}></span> Gray</td>
              <td>Neutral, calm expression</td>
            </tr>
            <tr>
              <td>😢 <strong>Sad</strong></td>
              <td><span className="color-box" style={{backgroundColor: '#ffa500'}}></span> Orange</td>
              <td>Sadness, sorrow, grief</td>
            </tr>
            <tr>
              <td>😲 <strong>Surprise</strong></td>
              <td><span className="color-box" style={{backgroundColor: '#00ffff'}}></span> Cyan</td>
              <td>Surprise, shock, amazement</td>
            </tr>
          </tbody>
        </table>
      </section>

      <section className="about-section">
        <h3>✨ Features</h3>
        <div className="features-grid">
          <div className="feature">
            <h4>📸 Image Detection</h4>
            <ul>
              <li>✅ Single or multiple face detection</li>
              <li>✅ Real-time emotion classification</li>
              <li>✅ Confidence scores for predictions</li>
              <li>✅ Probability distribution visualization</li>
              <li>✅ Color-coded bounding boxes</li>
            </ul>
          </div>
          <div className="feature">
            <h4>📹 Video Detection</h4>
            <ul>
              <li>✅ Frame-by-frame emotion tracking</li>
              <li>✅ Temporal smoothing for stable predictions</li>
              <li>✅ Video overlay with emotion labels</li>
              <li>✅ Statistical analysis and charts</li>
              <li>✅ Downloadable processed video</li>
            </ul>
          </div>
        </div>
      </section>

      <section className="about-section">
        <h3>💡 Tips for Best Results</h3>
        <div className="tips-grid">
          <div className="tip">
            <h4>For Images:</h4>
            <ol>
              <li><strong>Face Visibility:</strong> Ensure face is clearly visible and frontal</li>
              <li><strong>Lighting:</strong> Use good, even lighting (avoid shadows)</li>
              <li><strong>Size:</strong> Face should be at least 50x50 pixels</li>
              <li><strong>Obstructions:</strong> Remove sunglasses, masks, or heavy makeup</li>
              <li><strong>Expression:</strong> Make clear, expressive faces</li>
            </ol>
          </div>
          <div className="tip">
            <h4>For Videos:</h4>
            <ol>
              <li><strong>Duration:</strong> 5-60 seconds works best</li>
              <li><strong>Quality:</strong> Higher resolution = better detection</li>
              <li><strong>Stability:</strong> Keep camera steady</li>
              <li><strong>Faces:</strong> Ensure faces are visible throughout</li>
              <li><strong>Processing:</strong> Longer videos take more time</li>
            </ol>
          </div>
        </div>
      </section>

      <footer className="about-footer">
        <p><strong>Built with ❤️ using PyTorch • React • Flask • OpenCV</strong></p>
        <p className="copyright">Emotion Detection System © 2025</p>
      </footer>
    </div>
  );
};

export default About;
