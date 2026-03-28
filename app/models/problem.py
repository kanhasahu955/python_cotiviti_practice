from datetime import datetime
from typing import Optional

from sqlalchemy import Column, UniqueConstraint
from sqlalchemy.dialects.mysql import LONGTEXT
from sqlmodel import Field, SQLModel, Text

_TEXT = LONGTEXT().with_variant(Text(), "sqlite")


class Problem(SQLModel, table=True):
    """Curated practice problems (Python concepts + DSA) — global catalog + per-user custom."""

    __tablename__ = "problems"
    __table_args__ = (UniqueConstraint("practice_set_id", "slug", name="uq_problem_slug"),)

    id: Optional[int] = Field(default=None, primary_key=True)
    practice_set_id: int = Field(foreign_key="practice_sets.id", index=True)
    """If set, problem is owned by this user (custom LeetCode-style task)."""
    user_id: Optional[int] = Field(default=None, foreign_key="users.id", index=True)
    slug: str = Field(index=True, max_length=128)
    title: str = Field(max_length=255)
    description: str = Field(sa_column=Column(_TEXT, nullable=False))
    starter_code: str = Field(sa_column=Column(_TEXT, nullable=False))
    """Example stdin / input spec (LeetCode-style)."""
    sample_input: Optional[str] = Field(default=None, sa_column=Column(_TEXT, nullable=True))
    """Expected stdout for the sample (single testcase preview)."""
    sample_output: Optional[str] = Field(default=None, sa_column=Column(_TEXT, nullable=True))
    difficulty: str = Field(default="easy", max_length=32)
    sort_order: int = Field(default=0, index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
