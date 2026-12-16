"""FastAPI application: streaming run endpoint plus optional static frontend (local dev)."""
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles

from . import __version__
from .config import settings
from .schemas import RunRequest
from .stream import event_stream

app = FastAPI(
    title="CrewForge API",
    version=__version__,
    description="AI-powered research and content creation crew built with CrewAI.",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "version": __version__, "mode": "demo" if settings.demo_mode else "live"}


@app.post("/api/run")
def run(payload: RunRequest) -> StreamingResponse:
    """Run the crew and stream progress as newline-delimited JSON events."""
    return StreamingResponse(
        event_stream(payload.topic),
        media_type="application/x-ndjson",
        headers={"Cache-Control": "no-cache, no-transform", "X-Accel-Buffering": "no"},
    )


FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"
if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
