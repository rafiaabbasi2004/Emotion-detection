@echo off
echo ========================================
echo Starting Emotion Detection Backend
echo ========================================
echo.

cd backend

echo Checking for virtual environment...
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    echo.
)

echo Activating virtual environment...
call venv\Scripts\activate
echo.

echo Installing dependencies...
pip install -r requirements.txt
echo.

echo ========================================
echo Starting Flask API Server...
echo Backend will run on http://localhost:5000
echo ========================================
echo.
python app.py
