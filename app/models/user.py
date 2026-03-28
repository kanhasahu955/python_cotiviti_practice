from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class User(SQLModel, table=True):
    __tablename__ = "users"

    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True, max_length=64)
    password_hash: str = Field(max_length=128)
    salt: str = Field(max_length=64)
    display_name: str = Field(default="Learner", max_length=128)
    created_at: datetime = Field(default_factory=datetime.utcnow)
