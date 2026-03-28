from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class ExecutionRequest(BaseModel):
    user_id: int
    title: str = Field(default="Untitled Script", max_length=255)
    source_code: str
    stdin_input: str = ""
    language: str = Field(default="python", max_length=50)
    practice_set_id: Optional[int] = None
    workspace_file_id: Optional[int] = None
    code_kind: Optional[str] = Field(default=None, max_length=50)
    save_screenshot_to_history: bool = False
    """When True, capture a workspace PNG and persist it with the execution log."""


class ExecutionResult(BaseModel):
    user_id: int
    request_id: str
    title: str
    language: str = "python"
    source_code: str
    stdin_input: str = ""

    stdout_output: str = ""
    stderr_output: str = ""
    final_output: str = ""

    status: str
    return_code: int
    execution_time_ms: int

    file_path: str = ""
    log_message: str = ""
    created_at: datetime

    practice_set_id: Optional[int] = None
    workspace_file_id: Optional[int] = None
    code_kind: Optional[str] = None

    screenshot_blob: Optional[bytes] = None
    """Minified PNG bytes stored in DB."""

    screenshot_url: Optional[str] = None
    """Optional relative path under workspace (e.g. screenshots/<id>.png) or future CDN URL."""