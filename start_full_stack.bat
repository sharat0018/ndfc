@echo off
echo Starting NBFC Multi-Agent System...
echo.

echo [1/3] Starting Backend Server...
start "Backend Server" cmd /k "cd /d %~dp0 && python main.py"

echo [2/3] Waiting for backend to start...
timeout /t 5 /nobreak > nul

echo [3/3] Starting Frontend Development Server...
start "Frontend Server" cmd /k "cd /d %~dp0EY-TECH && npm run dev"

echo.
echo ========================================
echo   NBFC Multi-Agent System Started!
echo ========================================
echo.
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:5173
echo API Docs: http://localhost:8000/docs
echo.
echo Test Page: %~dp0test_frontend_backend.html
echo.
echo Press any key to open test page...
pause > nul
start "" "%~dp0test_frontend_backend.html"