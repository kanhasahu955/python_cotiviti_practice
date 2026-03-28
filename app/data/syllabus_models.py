"""Shared syllabus topic model (aligned with pythontutorial.net-style tracks)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class SyllabusTopic:
    slug: str
    title: str
    summary: str
    starter_code: str
    section: str
    """Optional link to the tutorial site (same topic family as pythontutorial.net)."""
    reference_url: Optional[str] = None
