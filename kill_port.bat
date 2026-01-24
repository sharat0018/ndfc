@echo off
echo Checking for processes using port 8000...
netstat -ano | findstr :8000
echo.
echo Killing processes using port 8000...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8000') do taskkill /f /pid %%a
echo.
echo Port 8000 should now be available.
pause