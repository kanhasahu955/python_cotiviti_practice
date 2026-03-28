from datetime import datetime
from typing import Optional

from sqlalchemy import Column, LargeBinary, Text
from sqlalchemy.dialects.mysql import LONGTEXT
from sqlmodel import Field, SQLModel

# MySQL maps bare `str` to VARCHAR(255); execution logs need LONGTEXT for code + formatted output.
_TEXT = LONGTEXT().with_variant(Text(), "sqlite")


class ExecutionLog(SQLModel, table=True):
    __tablename__ = "execution_logs"

    id: Optional[int] = Field(default=None, primary_key=True)

    user_id: int = Field(foreign_key="users.id", index=True)

    practice_set_id: Optional[int] = Field(default=None, foreign_key="practice_sets.id", index=True)
    workspace_file_id: Optional[int] = Field(default=None, foreign_key="workspace_nodes.id", index=True)
    code_kind: Optional[str] = Field(default=None, max_length=50, index=True)

    request_id: str = Field(index=True, nullable=False, max_length=100)
    title: str = Field(index=True, nullable=False, max_length=255)
    language: str = Field(default="python", index=True, nullable=False, max_length=50)

    source_code: str = Field(sa_column=Column(_TEXT, nullable=False))
    stdin_input: Optional[str] = Field(default=None, sa_column=Column(_TEXT, nullable=True))

    stdout_output: Optional[str] = Field(default=None, sa_column=Column(_TEXT, nullable=True))
    stderr_output: Optional[str] = Field(default=None, sa_column=Column(_TEXT, nullable=True))
    final_output: Optional[str] = Field(default=None, sa_column=Column(_TEXT, nullable=True))

    status: str = Field(index=True, nullable=False, max_length=50)
    return_code: int = Field(default=0, nullable=False)
    execution_time_ms: int = Field(default=0, nullable=False)

    file_path: Optional[str] = Field(default=None, sa_column=Column(_TEXT, nullable=True))
    log_message: Optional[str] = Field(default=None, sa_column=Column(_TEXT, nullable=True))

    screenshot_blob: Optional[bytes] = Field(
        default=None,
        sa_column=Column(LargeBinary(length=16_777_215)),
    )
    screenshot_url: Optional[str] = Field(default=None, max_length=1024)

    created_at: datetime = Field(default_factory=datetime.utcnow, index=True, nullable=False)