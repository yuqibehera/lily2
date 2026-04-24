"""
FastAPI Server for AI Desktop Agent
Provides REST API endpoints for the futuristic keyboard interface
"""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import asyncio
import uvicorn
import os

from core.agent import DesktopAgent
from config import settings
from utils.logger import setup_logger

logger = setup_logger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Lily AI Desktop Agent API",
    description="High-level AI desktop agent with Gemini integration",
    version="2.0.0"
)

# CORS middleware for web access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files for frontend assets
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

if os.path.exists("frontend"):
    app.mount("/static", StaticFiles(directory="frontend"), name="static")
    
    @app.get("/")
    async def serve_frontend():
        return FileResponse("frontend/index.html")
else:
    logger.warning("Frontend directory not found!")

# Global agent instance
agent: Optional[DesktopAgent] = None

# Pydantic models for API
class TextCommand(BaseModel):
    text: str

class AgentResponse(BaseModel):
    response: str
    history: List[Dict[str, Any]]

@app.on_event("startup")
async def startup_event():
    global agent
    logger.info("Starting AI Agent server...")
    os.makedirs("logs", exist_ok=True)
    agent = DesktopAgent()
    logger.info("AI Desktop Agent initialized")

@app.get("/health")
async def health_check():
    return {"status": "healthy", "agent_initialized": agent is not None}

@app.post("/agent/command", response_model=AgentResponse)
async def send_command(command: TextCommand):
    global agent
    if not agent:
        raise HTTPException(status_code=500, detail="Agent not initialized")
    
    try:
        response_text = await agent.run_command(command.text)
        return AgentResponse(
            response=response_text,
            history=agent.get_history()
        )
    except Exception as e:
        logger.error(f"Failed to execute command: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/agent/history")
async def clear_history():
    if agent:
        agent.clear_history()
    return {"message": "History cleared"}

def run_server():
    """Run the FastAPI server"""
    uvicorn.run(
        "api.server:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )

if __name__ == "__main__":
    run_server()
