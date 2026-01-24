@echo off
title NBFC Multi-Agent System Launcher
color 0A

echo.
echo ========================================
echo   NBFC Multi-Agent System Launcher
echo ========================================
echo.

echo [1/4] Checking if backend is running...
python -c "import requests; requests.get('http://localhost:8000/api/v1/health', timeout=2)" 2>nul
if %errorlevel% neq 0 (
    echo [2/4] Starting backend server...
    start "NBFC Backend" cmd /k "title NBFC Backend && cd /d %~dp0 && python main.py"
    echo [3/4] Waiting for backend to initialize...
    timeout /t 8 /nobreak > nul
) else (
    echo [2/4] Backend already running!
    echo [3/4] Skipping backend startup...
)

echo [4/4] Opening test page...
start "" "%~dp0final_connection_test.html"

echo.
echo ========================================
echo   System Status
echo ========================================
echo.
echo Backend:    http://localhost:8000
echo API Docs:   http://localhost:8000/docs  
echo Test Page:  Opened in browser
echo.
echo To start React frontend:
echo   cd EY-TECH
echo   npm run dev
echo.
echo Frontend will be at: http://localhost:5173
echo.
echo Press any key to exit...
pause > nul