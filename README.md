# VoicePilot — Voice-Controlled Browser Agent

A Chrome/Edge browser extension that allows users to control and interact with web pages using natural-language voice commands.

## Architecture

- **Extension (`extension/`)**: Manifest V3 extension with React popup, content scripts for DOM extraction & element grounding, and a background service worker.
- **Backend (`backend/`)**: FastAPI service orchestrating the ReAct agent loop, LLM tool-calling, and WebSocket communication.
- **Agent**: Observe → Reason → Act loop executing safe, structured browser actions.

## Quick Start

### 1. Backend Setup
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
cp ../.env.example .env
uvicorn app.main:app --reload --port 8000
```

### 2. Extension Setup
```bash
cd extension
npm install
npm run build
```
Load the `extension/dist` directory into Chrome/Edge at `chrome://extensions` (Enable "Developer mode" -> "Load unpacked").
