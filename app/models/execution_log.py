from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field


class ExecutionLog(SQLModel, table=True):
    __tablename__ = "execution_logs"

    id: Optional[int] = Field(default=None, primary_key=True)

    request_id: str = Field(index=True, nullable=False, max_length=100)
    title: str = Field(index=True, nullable=False, max_length=255)
    language: str = Field(default="python", index=True, nullable=False, max_length=50)

    source_code: str
    stdin_input: Optional[str] = None

    stdout_output: Optional[str] = None
    stderr_output: Optional[str] = None
    final_output: Optional[str] = None

    status: str = Field(index=True, nullable=False, max_length=50)
    return_code: int = Field(default=0, nullable=False)
    execution_time_ms: int = Field(default=0, nullable=False)

    file_path: Optional[str] = None
    log_message: Optional[str] = None

    created_at: datetime = Field(default_factory=datetime.utcnow, index=True, nullable=False)