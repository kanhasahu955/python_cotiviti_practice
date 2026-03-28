from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class PracticeSet(SQLModel, table=True):
    """Logical practice area: Python fundamentals, DSA, etc."""

    __tablename__ = "practice_sets"

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True, max_length=128)
    slug: str = Field(index=True, max_length=64, unique=True)
    description: Optional[str] = Field(default=None, max_length=512)
    kind: str = Field(default="python", max_length=32, index=True)
    sort_order: int = Field(default=0, index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
