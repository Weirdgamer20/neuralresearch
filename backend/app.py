"""
FastAPI Server for Autonomous Deep Research System.
Provides REST and SSE endpoints for live agent execution, streaming updates,
LaTeX document preview, BibTeX export, and session persistence.
"""

import os
import json
import asyncio
from pathlib import Path
from typing import Dict, Any, Optional, List
from fastapi import FastAPI, HTTPException, Request, BackgroundTasks
from fastapi.responses import HTMLResponse, StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv()

from backend.services.ai_client import AIClient
from backend.services.scholar_service import ScholarService
from backend.services.latex_compiler import LatexEngine
from backend.agents.orchestrator import ResearchOrchestrator

app = FastAPI(
    title="Autonomous Academic Deep Researcher",
    description="Multi-agent deep research and human-grade academic paper generator",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global services
ai_client = AIClient()
scholar_service = ScholarService()
latex_engine = LatexEngine(output_dir="outputs")
orchestrator = ResearchOrchestrator(ai_client, scholar_service, latex_engine)

active_queues: Dict[str, asyncio.Queue] = {}
session_results: Dict[str, Any] = {}


class ResearchRequest(BaseModel):
    topic: str = Field(..., description="The core research topic or hypothesis")
    focus_area: Optional[str] = Field(default="", description="Specific technical angle or domain")
    target_venue: Optional[str] = Field(default="NeurIPS/IEEE", description="Conference or journal style")
    authors: Optional[List[str]] = Field(default_factory=lambda: ["Lead Scientist", "Autonomous Research System"])
    max_papers: Optional[int] = Field(default=12, description="Target bibliography depth")
    model: Optional[str] = Field(default="antigravity-native", description="AI model to use")


class SettingsRequest(BaseModel):
    gemini_api_key: Optional[str] = ""
    model: Optional[str] = "antigravity-native"


@app.get("/api/status")
async def get_status():
    """Returns AI configuration status and available models."""
    return {
        "status": "online",
        "has_api_key": True,  # Antigravity is active by default without requiring manual API key!
        "engine_mode": ai_client.engine_mode(),
        "default_model": ai_client.default_model,
        "available_models": [
            {"id": "antigravity-native", "name": "Antigravity Built-in (No API Key Required)"},
            {"id": "gemini-3.8-flash-low", "name": "Antigravity / Gemini 3.8 Flash"},
            {"id": "gemini-4-hydrogen-high", "name": "Antigravity / Gemini 4 Hydrogen"},
            {"id": "gemini-2.5-pro", "name": "Gemini 2.5 Pro (External API Key)"}
        ]
    }


@app.post("/api/settings")
async def update_settings(req: SettingsRequest):
    """Dynamically set the Gemini API key or switch engine modes."""
    if req.gemini_api_key and req.gemini_api_key.strip():
        ai_client.set_api_key(req.gemini_api_key.strip())
    if req.model:
        ai_client.default_model = req.model.strip()
    return {
        "success": True,
        "message": f"Configured engine: {ai_client.engine_mode()}"
    }


@app.post("/api/research/start")
async def start_research(req: ResearchRequest, background_tasks: BackgroundTasks):
    """Initiates an autonomous multi-agent deep research session."""
    if req.model:
        ai_client.default_model = req.model

    import uuid
    session_id = f"res_{uuid.uuid4().hex[:10]}"
    queue = asyncio.Queue()
    active_queues[session_id] = queue

    async def run_pipeline():
        try:
            async for event in orchestrator.execute_research(
                topic=req.topic,
                focus_area=req.focus_area or "",
                target_venue=req.target_venue or "NeurIPS/IEEE",
                author_names=req.authors,
                max_papers=req.max_papers or 12
            ):
                await queue.put(event)
                if event.get("type") == "research_complete":
                    session_results[session_id] = event

            await queue.put({"type": "end"})
        except Exception as e:
            await queue.put({"type": "error", "message": str(e)})
            await queue.put({"type": "end"})

    asyncio.create_task(run_pipeline())

    return {
        "session_id": session_id,
        "topic": req.topic,
        "stream_url": f"/api/research/stream/{session_id}"
    }


@app.get("/api/research/stream/{session_id}")
async def stream_research(session_id: str):
    """Server-Sent Events endpoint for real-time progress and draft streaming."""
    if session_id not in active_queues:
        raise HTTPException(status_code=404, detail="Session not found or already completed.")

    queue = active_queues[session_id]

    async def event_generator():
        while True:
            event = await queue.get()
            if event.get("type") == "end":
                yield f"data: {json.dumps({'type': 'end'})}\n\n"
                break
            yield f"data: {json.dumps(event)}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


@app.get("/api/research/download/{session_id}/{file_type}")
async def download_file(session_id: str, file_type: str):
    """Download paper.tex, references.bib, or zip bundle."""
    base_dir = Path("outputs") / session_id
    if not base_dir.exists():
        raise HTTPException(status_code=404, detail="Session folder not found.")

    if file_type == "tex":
        file_path = base_dir / "paper.tex"
        filename = f"{session_id}_paper.tex"
        media_type = "text/plain"
    elif file_type == "bib":
        file_path = base_dir / "references.bib"
        filename = f"{session_id}_references.bib"
        media_type = "text/plain"
    elif file_type == "zip":
        file_path = base_dir / f"{session_id}_latex_bundle.zip"
        filename = f"{session_id}_latex_bundle.zip"
        media_type = "application/zip"
    else:
        raise HTTPException(status_code=400, detail="Invalid file type. Choose tex, bib, or zip.")

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Requested file does not exist yet.")

    return FileResponse(path=file_path, filename=filename, media_type=media_type)


@app.get("/api/history")
async def get_history():
    """Lists saved research sessions from outputs directory."""
    outputs_dir = Path("outputs")
    if not outputs_dir.exists():
        return []

    sessions = []
    for s_dir in outputs_dir.iterdir():
        if s_dir.is_dir() and s_dir.name.startswith("res_"):
            meta_path = s_dir / "metadata.json"
            if meta_path.exists():
                try:
                    with open(meta_path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        sessions.append(data)
                except Exception:
                    pass
    return sessions


# Mount frontend static assets
frontend_dir = Path("frontend")
frontend_dir.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory="frontend"), name="static")


@app.get("/", response_class=HTMLResponse)
async def serve_index():
    index_file = Path("frontend") / "index.html"
    if index_file.exists():
        with open(index_file, "r", encoding="utf-8") as f:
            return f.read()
    return "<h1>NeuralResearch Workstation</h1><p>Frontend loading...</p>"
