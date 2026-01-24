@echo off
echo Starting NBFC Multi-Agent System...
echo.

echo Installing Python dependencies...
pip install -r requirements.txt

echo.
echo Starting Backend Server...
start "Backend Server" cmd /k "python main.py"

echo Waiting for backend to start...
timeout /t 5 /nobreak > nul

echo.
echo Starting Frontend Development Server...
cd EY-TECH
start "Frontend Server" cmd /k "npm run dev"

echo.
echo System started successfully!
echo Backend: http://localhost:8000
echo Frontend: http://localhost:5173
echo API Docs: http://localhost:8000/docs
echo.
pause