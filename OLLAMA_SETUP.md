# Ollama Setup Instructions

## Install Ollama

### Windows
1. Download Ollama from: https://ollama.ai/download
2. Run the installer
3. Open Command Prompt or PowerShell

### Verify Installation
```bash
ollama --version
```

## Install qwen2.5:1b Model
```bash
ollama pull qwen2.5:1b
```

## Start Ollama Server
```bash
ollama serve
```

## Test the Model
```bash
ollama run qwen2.5:1b "Hello, tell me about Indian stock market"
```

## Integration Complete

The DHAN AI investment chatbot now uses:
- **Ollama qwen2.5:1b** model running locally
- **Same interface** as NBFC chatbot
- **Simplified model selection** (removed Gemini/Granite options)
- **Live market data** integration maintained
- **Indian market focus** with ₹ currency

## Usage

1. Start Ollama server: `ollama serve`
2. Run the startup script: `.\start_servers.bat`
3. Navigate to Investment Chat in the sidebar
4. Chat with the AI about Indian stocks, SIPs, mutual funds

The system will show an error message if Ollama is not running.