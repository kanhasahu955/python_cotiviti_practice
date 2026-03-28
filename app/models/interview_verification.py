"""Proctored voice interview: ID capture + verification record."""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class InterviewVerification(SQLModel, table=True):
    __tablename__ = "interview_verifications"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(index=True)
    candidate_name: str = Field(max_length=256)
    address: Optional[str] = Field(default=None, max_length=1024)
    profile_summary: Optional[str] = Field(default=None, max_length=4096)
    latitude: Optional[float] = Field(default=None)
    longitude: Optional[float] = Field(default=None)
    location_label: Optional[str] = Field(default=None, max_length=512)
    verification_status: str = Field(default="id_captured", max_length=64)
    id_document_type: Optional[str] = Field(default=None, max_length=32)
    screenshot_path: Optional[str] = Field(default=None, max_length=1024)
    proctoring_notes_json: Optional[str] = Field(default=None, max_length=8192)
    created_at: datetime = Field(default_factory=datetime.utcnow)
