import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from app.api import tasks_router, ws_router

load_dotenv()

app = FastAPI(
    title="VoicePilot Backend",
    description="Backend agent runtime for the VoicePilot voice-controlled browser extension.",
    version="0.1.0"
)

# CORS setup for Chrome Extension & Web UI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Permits Chrome Extension requests (chrome-extension://*)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tasks_router)
app.include_router(ws_router)


@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "service": "VoicePilot Backend",
        "llm_provider": os.getenv("LLM_PROVIDER", "gemini")
    }


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")
    uvicorn.run("app.main:app", host=host, port=port, reload=True)
