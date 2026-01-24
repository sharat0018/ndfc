@echo off
echo Setting up Ollama with qwen2.5:1b model...
echo.

REM Check if Ollama is installed
ollama --version >nul 2>&1
if errorlevel 1 (
    echo Ollama not found. Please install from: https://ollama.ai/download
    echo After installation, run this script again.
    pause
    exit /b 1
)

echo Ollama found. Downloading qwen2.5:1b model...
ollama pull qwen2.5:1b

echo.
echo Starting Ollama server...
start "Ollama Server" cmd /k "ollama serve"

echo.
echo Testing the model...
timeout /t 3 /nobreak >nul
ollama run qwen2.5:1b "Hello, tell me about Indian stock market in 2 sentences"

echo.
echo Setup complete! Ollama is running with qwen2.5:1b model.
echo You can now start the NBFC system.
pause