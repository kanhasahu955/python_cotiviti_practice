from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class ExecutionRequest(BaseModel):
    title: str = Field(default="Untitled Script", max_length=255)
    source_code: str
    stdin_input: str = ""


class ExecutionResult(BaseModel):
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