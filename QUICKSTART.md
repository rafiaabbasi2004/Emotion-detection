# 🚀 QUICK START GUIDE

## ⚡ Fast Setup (2 Steps)

### Step 1: Start Backend
Double-click `start-backend.bat` or run in terminal:
```bash
.\start-backend.bat
```

This will:
- Create virtual environment (if needed)
- Install Python dependencies
- Start Flask API at http://localhost:5000

### Step 2: Start Frontend (New Terminal)
Double-click `start-frontend.bat` or run in terminal:
```bash
.\start-frontend.bat
```

This will:
- Install Node dependencies (if needed)
- Start React app at http://localhost:3000
- Open browser automatically

## ✅ That's It!

Your browser will open to http://localhost:3000 and you're ready to:
- Upload images for emotion detection
- Process videos with emotion overlays
- View probability charts and statistics

## 🔧 Manual Setup (If Scripts Don't Work)

### Backend:
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

### Frontend (New Terminal):
```bash
cd frontend
npm install
npm start
```

## ❓ Troubleshooting

**Backend won't start:**
- Make sure Python 3.8+ is installed: `python --version`
- Check if port 5000 is free
- Verify `best_model.pth` is in backend folder

**Frontend won't start:**
- Make sure Node.js 16+ is installed: `node --version`
- Check if port 3000 is free
- Try `npm cache clean --force` then `npm install`

**Connection Error:**
- Backend must be running BEFORE frontend
- Check backend is at http://localhost:5000
- Verify `.env` file in frontend has `REACT_APP_API_URL=http://localhost:5000`

## 📝 Requirements

- Python 3.8+
- Node.js 16+
- 4GB RAM minimum (8GB recommended)
- GPU optional (runs on CPU)

## 🎯 Usage Tips

**For Best Results:**
- Images: Clear frontal faces, good lighting
- Videos: 5-60 seconds, stable camera
- Formats: JPG/PNG for images, MP4 for videos

## 📚 Need More Help?

Check the main README.md for:
- Detailed setup instructions
- API documentation
- Deployment guides
- Troubleshooting section

---

**Happy Emotion Detecting! 🎭**
