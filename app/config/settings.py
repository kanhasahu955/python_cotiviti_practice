import os
from dataclasses import dataclass
from dotenv import load_dotenv
from pathlib import Path

# Repo root (parent of `app/`) so `.env` loads even when Streamlit’s cwd is not the project root.
_REPO_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(_REPO_ROOT / ".env")
load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[1]

@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "AutoForge")
    app_env: str = os.getenv("APP_ENV", "development")
    app_debug: bool = os.getenv("APP_DEBUG", "false").lower() == "true"
    # Logging: LOG_LEVEL=DEBUG|INFO|WARNING|ERROR — LOG_FORMAT=text|json (json for prod aggregators)
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    log_format: str = os.getenv("LOG_FORMAT", "text")

    @property
    def is_production(self) -> bool:
        return (self.app_env or "").lower() in ("production", "prod")

    @property
    def is_development(self) -> bool:
        return not self.is_production

    mysql_host: str = os.getenv("MYSQL_HOST", "127.0.0.1")
    mysql_port: int = int(os.getenv("MYSQL_PORT", "3306"))
    mysql_user: str = os.getenv("MYSQL_USER", "root")
    mysql_password: str = os.getenv("MYSQL_PASSWORD", "password")
    mysql_database: str = os.getenv("MYSQL_DATABASE", "interview_mar_26_cotiviti")

    python_run_timeout_seconds: int = int(os.getenv("PYTHON_RUN_TIMEOUT_SECONDS", "10"))
    python_executable: str = os.getenv("PYTHON_EXECUTABLE", "python")
    workspace_dir: str = os.getenv("WORKSPACE_DIR",str(BASE_DIR / "workspace"))

    # Optional: RapidAPI key for JSearch (Indeed-backed job aggregator) — enables in-app listings.
    # Subscribe at https://rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch — free tier available.
    rapidapi_key: str = os.getenv("RAPIDAPI_KEY", "")
    jsearch_rapidapi_host: str = os.getenv("JSEARCH_RAPIDAPI_HOST", "jsearch.p.rapidapi.com")

    # Optional HTTPS URL returning JSON: list of problems or {"problems": [...]} (merged with bundled DSA catalog).
    dsa_catalog_url: str = os.getenv("DSA_CATALOG_URL", "")

    # Mock interview + realtime AI (OpenAI-compatible Chat Completions API).
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    openai_base_url: str = os.getenv("OPENAI_BASE_URL", "")

    # Optional LiveKit (voice/video) — tokens are for external clients; Streamlit stays text-first.
    livekit_url: str = os.getenv("LIVEKIT_URL", "")
    livekit_api_key: str = os.getenv("LIVEKIT_API_KEY", "")
    livekit_api_secret: str = os.getenv("LIVEKIT_API_SECRET", "")
    # Must match `agent_name` in livekit_agent/agent_worker.py (RoomAgentDispatch in JWT).
    livekit_voice_agent_name: str = (
        os.getenv("LIVEKIT_VOICE_AGENT_NAME") or os.getenv("LIVEKIT_AGENT_NAME") or "interview-agent"
    ).strip()
    # Static voice client (voice_client/index.html) — `make voice-client` default port 8765
    voice_client_origin: str = os.getenv("VOICE_CLIENT_ORIGIN", "http://localhost:8765")
    # Proctored ID capture API (`make interview-capture-api`) — HMAC must match Streamlit voice URL suffix
    interview_capture_secret: str = os.getenv("INTERVIEW_CAPTURE_SECRET", "")
    interview_captures_dir: str = os.getenv(
        "INTERVIEW_CAPTURES_DIR",
        str(BASE_DIR / "data" / "interview_captures"),
    )
    interview_capture_host: str = os.getenv("INTERVIEW_CAPTURE_HOST", "127.0.0.1")
    interview_capture_port: int = int(os.getenv("INTERVIEW_CAPTURE_PORT", "8777"))
    interview_capture_api_public_url: str = os.getenv(
        "INTERVIEW_CAPTURE_API_PUBLIC_URL",
        "http://127.0.0.1:8777",
    )
    # OpenCV proctor WS (`make proctor-opencv-api`) — browser sends JPEG frames for server Haar + luma
    proctor_opencv_host: str = os.getenv("PROCTOR_OPENCV_HOST", "127.0.0.1")
    proctor_opencv_port: int = int(os.getenv("PROCTOR_OPENCV_PORT", "8778"))
    proctor_opencv_ws_public_url: str = os.getenv(
        "PROCTOR_OPENCV_WS_PUBLIC_URL",
        "ws://127.0.0.1:8778/ws/proctor",
    )

    @property
    def database_url(self) -> str:
        return (
            f"mysql+pymysql://{self.mysql_user}:{self.mysql_password}"
            f"@{self.mysql_host}:{self.mysql_port}/{self.mysql_database}?charset=utf8mb4"
        )


settings = Settings()