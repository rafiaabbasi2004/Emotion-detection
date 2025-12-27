# 🎭 Emotion Detection System

A full-stack web application for real-time emotion detection from images and videos using deep learning.

## 🌟 Features

- **Image Detection**: Upload images and detect emotions with confidence scores
- **Video Detection**: Process videos frame-by-frame with temporal smoothing
- **7 Emotions**: Angry, Disgust, Fear, Happy, Neutral, Sad, Surprise
- **Modern UI**: React frontend with responsive design
- **REST API**: Flask backend with PyTorch model
- **Visual Analytics**: Probability charts and statistics

## 🏗️ Architecture

```
emotion-detection/
├── backend/              # Python Flask API + PyTorch Model
│   ├── app.py           # Flask REST API server
│   ├── model.py         # ResNet-34 emotion detector
│   ├── process_image.py # Image processing logic
│   ├── process_video.py # Video processing logic
│   ├── utils.py         # Utility functions
│   ├── best_model.pth   # Trained model weights
│   └── requirements.txt # Python dependencies
│
├── frontend/            # React Web Application
│   ├── public/          # Static files
│   ├── src/
│   │   ├── components/  # React components
│   │   ├── services/    # API service layer
│   │   ├── App.jsx      # Main app component
│   │   └── App.css      # Styles
│   └── package.json     # Node dependencies
│
└── README.md           # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Node.js 16+
- pip (Python package manager)
- npm or yarn (Node package manager)

### Backend Setup

1. **Navigate to backend directory**:
   ```bash
   cd backend
   ```

2. **Create virtual environment** (recommended):
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Start the Flask server**:
   ```bash
   python app.py
   ```

   The backend API will be available at `http://localhost:5000`

### Frontend Setup

1. **Navigate to frontend directory** (in a new terminal):
   ```bash
   cd frontend
   ```

2. **Install Node dependencies**:
   ```bash
   npm install
   ```

3. **Start the React development server**:
   ```bash
   npm start
   ```

   The frontend will open automatically at `http://localhost:3000`

## 📡 API Endpoints

### Health Check
```
GET /api/health
```
Returns model status and configuration.

### Image Detection
```
POST /api/detect-image
Content-Type: multipart/form-data
Body: image file

Response: {
  success: true,
  emotion: "Happy",
  confidence: 95.2,
  num_faces: 1,
  result_image: "base64_encoded_image",
  chart_image: "base64_encoded_chart"
}
```

### Video Detection
```
POST /api/detect-video
Content-Type: multipart/form-data
Body: video file

Response: {
  success: true,
  output_filename: "processed_video.mp4",
  chart_image: "base64_encoded_chart",
  result_text: "markdown_formatted_results",
  dominant_emotion: "Happy"
}
```

### Download Video
```
GET /api/download-video/<filename>
```
Downloads the processed video file.

## 🎨 Tech Stack

### Backend
- **Framework**: Flask 3.0
- **Deep Learning**: PyTorch 2.1, torchvision
- **Computer Vision**: OpenCV, Pillow
- **Data Processing**: NumPy, Pandas
- **Visualization**: Matplotlib
- **CORS**: Flask-CORS

### Frontend
- **Framework**: React 18
- **HTTP Client**: Axios
- **File Upload**: react-dropzone
- **Charts**: Chart.js, react-chartjs-2
- **Styling**: Custom CSS with responsive design

### Model
- **Architecture**: ResNet-34 (Modified for grayscale)
- **Dataset**: FER-2013 (35,887 images)
- **Classes**: 7 emotions
- **Input**: 224x224 grayscale images
- **Accuracy**: ~70% validation accuracy

## 🎯 Usage Guide

### Image Detection

1. Click on the **"📸 Image Detection"** tab
2. Drag & drop an image or click to browse
3. Supported formats: JPG, PNG, BMP
4. Click **"🔍 Detect Emotion"**
5. View results:
   - Annotated image with emotion labels
   - Probability distribution chart
   - Confidence scores

### Video Detection

1. Click on the **"📹 Video Detection"** tab
2. Drag & drop a video or click to browse
3. Supported formats: MP4, AVI, MOV
4. Click **"🎬 Process Video"**
5. Wait for processing (progress bar shows status)
6. View results:
   - Emotion statistics chart
   - Frame-by-frame analysis
   - Download processed video

### Best Practices

**For Images:**
- Use clear frontal face images
- Ensure good lighting (avoid shadows)
- Face should be at least 50x50 pixels
- Remove obstructions (sunglasses, masks)
- Make clear, expressive faces

**For Videos:**
- Duration: 5-60 seconds works best
- Use higher resolution for better detection
- Keep camera stable
- Ensure faces are visible throughout
- Note: Longer videos take more processing time

## 🔧 Configuration

### Backend Configuration

Edit `backend/app.py`:
```python
# Change server port
app.run(host='0.0.0.0', port=5000, debug=True)

# Adjust file size limits
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB
```

### Frontend Configuration

Edit `frontend/.env`:
```
REACT_APP_API_URL=http://localhost:5000
```

For production, update this to your backend server URL.

## 🐛 Troubleshooting

### Backend Issues

**Model not loading:**
- Ensure `best_model.pth` is in the `backend/` directory
- Check Python version (3.8+ required)
- Verify PyTorch installation: `pip list | grep torch`

**Face detector error:**
- Cascade file will download automatically
- Check internet connection for first run
- Verify OpenCV installation: `python -c "import cv2; print(cv2.__version__)"`

**Port already in use:**
```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# macOS/Linux
lsof -i :5000
kill -9 <PID>
```

### Frontend Issues

**API connection error:**
- Verify backend is running at `http://localhost:5000`
- Check CORS configuration in `backend/app.py`
- Ensure `.env` file has correct API URL

**Dependencies not installing:**
```bash
# Clear npm cache
npm cache clean --force
rm -rf node_modules package-lock.json
npm install
```

**Port 3000 in use:**
- React will prompt to use different port
- Or set custom port: `PORT=3001 npm start` (macOS/Linux)
- Windows: `set PORT=3001 && npm start`

## 📊 Model Details

### Architecture
- Base: ResNet-34 with modified first convolutional layer for grayscale input
- Classifier: Custom fully-connected layers with dropout
- Activation: ReLU with BatchNorm
- Output: 7-class softmax

### Training
- Dataset: FER-2013 (Facial Expression Recognition 2013)
- Training samples: 28,709
- Validation samples: 7,178
- Image size: 224x224 grayscale
- Augmentation: Random horizontal flip, rotation, color jitter

### Emotions & Colors
| Emotion  | Color   | Description                    |
|----------|---------|--------------------------------|
| Angry    | Red     | Anger, frustration, annoyance  |
| Disgust  | Purple  | Disgust, revulsion, dislike    |
| Fear     | Magenta | Fear, anxiety, worry           |
| Happy    | Green   | Joy, happiness, contentment    |
| Neutral  | Gray    | Neutral, calm expression       |
| Sad      | Orange  | Sadness, sorrow, grief         |
| Surprise | Cyan    | Surprise, shock, amazement     |

## 📝 Development

### Adding New Features

**Backend:**
1. Add new endpoint in `backend/app.py`
2. Update processing logic in relevant files
3. Test with Postman or curl

**Frontend:**
1. Create new component in `frontend/src/components/`
2. Add API call in `frontend/src/services/api.js`
3. Update routing in `App.jsx`

### Testing

**Backend:**
```bash
# Test health endpoint
curl http://localhost:5000/api/health

# Test image detection
curl -X POST -F "image=@test.jpg" http://localhost:5000/api/detect-image
```

**Frontend:**
```bash
npm test
```

## 🚢 Deployment

### Backend (Flask)

**Option 1: Gunicorn (Production)**
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

**Option 2: Docker**
```dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "app.py"]
```

### Frontend (React)

**Build for production:**
```bash
npm run build
```

**Deploy to:**
- **Vercel**: `vercel deploy`
- **Netlify**: `netlify deploy`
- **Static hosting**: Upload `build/` folder

Update `.env` with production backend URL before building.

## 📄 License

This project is for educational purposes.

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## 📞 Support

For issues or questions:
- Check the troubleshooting section
- Review API documentation
- Verify model file integrity

## 🎓 Credits

- **Model**: ResNet-34 architecture
- **Dataset**: FER-2013 (Kaggle)
- **Framework**: PyTorch, React, Flask
- **Libraries**: OpenCV, Matplotlib, Axios

---

**Built with ❤️ using PyTorch • React • Flask • OpenCV**

*Emotion Detection System © 2025*
