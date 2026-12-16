"""Vercel entry point: exposes the FastAPI app as a Python serverless function."""
import os
import sys
from pathlib import Path

# On Vercel the file system is read-only except /tmp. CrewAI writes small storage and config
# files under the user's home folder, so point every home-based location to /tmp *before*
# CrewAI is imported.
for _key in ("HOME", "XDG_DATA_HOME", "XDG_CONFIG_HOME", "XDG_CACHE_HOME"):
    os.environ[_key] = "/tmp"
os.environ.setdefault("CREWAI_STORAGE_DIR", "crewforge")
os.environ.setdefault("CREWAI_DISABLE_TELEMETRY", "true")
os.environ.setdefault("OTEL_SDK_DISABLED", "true")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.app.main import app  # noqa: E402,F401