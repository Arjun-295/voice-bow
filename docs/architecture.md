# VoicePilot Architecture

## Overview
VoicePilot connects a Manifest V3 browser extension to a Python FastAPI backend hosting a ReAct agent runtime.

```text
User Voice → Web Speech API (Popup)
    ↓
Extension WebSocket Client
    ↕
FastAPI WebSocket Endpoint (/ws/agent/{task_id})
    ↕
Agent Runtime (ReAct Loop)
    ↕
LLM (Tool Calling via Gemini / OpenAI)
    ↕
Browser Action Execution (Content Script & Service Worker)
    ↕
Web Page DOM
```

## Component Boundaries
- **Extension**: Responsible for microphone input, Web Speech API speech-to-text, DOM inspection, element tagging (`e1`, `e2`, ...), and safe DOM action execution (`click`, `type`, `scroll`).
- **Backend**: Responsible for task state, LLM prompt & context engineering, structured tool calling, confirmation evaluation, and retry recovery.
