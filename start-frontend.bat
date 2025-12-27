@echo off
echo ========================================
echo Starting Emotion Detection Frontend
echo ========================================
echo.

cd frontend

echo Installing dependencies...
if not exist "node_modules" (
    echo Running npm install...
    call npm install
    echo.
)

echo ========================================
echo Starting React Development Server...
echo Frontend will run on http://localhost:3000
echo ========================================
echo.
call npm start
