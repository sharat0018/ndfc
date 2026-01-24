@echo off
echo Starting NBFC Multi-Agent System with Investment Chat Integration...
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    pause
    exit /b 1
)

REM Start DHAN AI Flask server in background
echo Starting DHAN AI Investment Server on port 5000...
cd /d "C:\Users\shara\Documents\DHAN AI"
start "DHAN AI Server" cmd /k "python app.py"

REM Wait a moment for DHAN AI server to start
timeout /t 3 /nobreak >nul

REM Start NBFC FastAPI server
echo Starting NBFC FastAPI Server on port 8000...
cd /d "C:\Users\shara\Documents\cypher"
echo.
echo Both servers are starting...
echo - DHAN AI Investment Server: http://127.0.0.1:5000
echo - NBFC FastAPI Server: http://127.0.0.1:8000
echo - Frontend: http://localhost:5173 (start separately with npm run dev)
echo.
python main.py

pause