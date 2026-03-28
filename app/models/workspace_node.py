from datetime import datetime
from typing import Optional

from sqlalchemy import Column, UniqueConstraint
from sqlalchemy.dialects.mysql import LONGTEXT
from sqlmodel import Field, SQLModel, Text

_TEXT = LONGTEXT().with_variant(Text(), "sqlite")


class WorkspaceNode(SQLModel, table=True):
    """File or folder inside a practice set (tree via parent_id)."""

    __tablename__ = "workspace_nodes"
    __table_args__ = (UniqueConstraint("user_id", "practice_set_id", "materialized_path", name="uq_ws_user_path"),)

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    practice_set_id: int = Field(foreign_key="practice_sets.id", index=True)
    parent_id: Optional[int] = Field(default=None, foreign_key="workspace_nodes.id", index=True)

    name: str = Field(max_length=255)
    is_folder: bool = Field(default=False, index=True)
    materialized_path: str = Field(index=True, max_length=512)

    content: Optional[str] = Field(default=None, sa_column=Column(_TEXT, nullable=True))
    language: str = Field(default="python", max_length=50)
    display_title: Optional[str] = Field(default=None, max_length=255)

    sort_order: int = Field(default=0)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
