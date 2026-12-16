"""Application settings, read from environment variables (.env supported)."""
import os

from dotenv import load_dotenv

load_dotenv()


def _flag(name: str, default: str = "false") -> bool:
    return os.getenv(name, default).strip().lower() in {"1", "true", "yes", "on"}


class Settings:
    """Runtime configuration. Demo mode is used automatically when no API key is set."""

    def __init__(self) -> None:
        self.groq_api_key: str = os.getenv("GROQ_API_KEY", "").strip()
        self.model: str = os.getenv("CREW_MODEL", "llama-3.3-70b-versatile")
        self.llm_base_url: str = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1")
        self.serper_api_key: str = os.getenv("SERPER_API_KEY", "").strip()
        self.demo_mode: bool = _flag("DEMO_MODE") or not self.groq_api_key
        self.demo_step_delay: float = float(os.getenv("DEMO_STEP_DELAY", "1.6"))
        origins = os.getenv("CORS_ORIGINS", "*")
        self.cors_origins: list[str] = [o.strip() for o in origins.split(",") if o.strip()]


settings = Settings()