import os
from dataclasses import dataclass
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

BASE_DIR = Path(__file__).resolve().parents[1]

@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "Interview Python Workspace")
    app_env: str = os.getenv("APP_ENV", "development")
    app_debug: bool = os.getenv("APP_DEBUG", "false").lower() == "true"

    mysql_host: str = os.getenv("MYSQL_HOST", "127.0.0.1")
    mysql_port: int = int(os.getenv("MYSQL_PORT", "3306"))
    mysql_user: str = os.getenv("MYSQL_USER", "root")
    mysql_password: str = os.getenv("MYSQL_PASSWORD", "password")
    mysql_database: str = os.getenv("MYSQL_DATABASE", "interview_mar_26_cotiviti")

    python_run_timeout_seconds: int = int(os.getenv("PYTHON_RUN_TIMEOUT_SECONDS", "10"))
    python_executable: str = os.getenv("PYTHON_EXECUTABLE", "python")
    workspace_dir: str = os.getenv("WORKSPACE_DIR",str(BASE_DIR / "workspace"))

    @property
    def database_url(self) -> str:
        return (
            f"mysql+pymysql://{self.mysql_user}:{self.mysql_password}"
            f"@{self.mysql_host}:{self.mysql_port}/{self.mysql_database}?charset=utf8mb4"
        )


settings = Settings()