"""
Python syllabus: pythontutorial.net-style track + advanced stdlib / interview drills.
See https://www.pythontutorial.net/ for the public tutorial site this track mirrors.
"""

from __future__ import annotations

from typing import Optional

from data.python_syllabus_advanced import SECTIONS_ORDER as SECTIONS_ADV
from data.python_syllabus_advanced import TOPICS as TOPICS_ADV
from data.python_syllabus_pt_topics import SECTIONS_ORDER as SECTIONS_PT
from data.python_syllabus_pt_topics import TOPICS as TOPICS_PT
from data.syllabus_models import SyllabusTopic

# Preserve order: main tutorial path first, then numbered extra sections.
SECTIONS_ORDER = list(dict.fromkeys(list(SECTIONS_PT) + [s for s in SECTIONS_ADV if s not in SECTIONS_PT]))
TOPICS = TOPICS_PT + TOPICS_ADV


def topics_by_section() -> dict[str, list[SyllabusTopic]]:
    out: dict[str, list[SyllabusTopic]] = {s: [] for s in SECTIONS_ORDER}
    for t in TOPICS:
        out.setdefault(t.section, []).append(t)
    return out


def find_topic(slug: str) -> Optional[SyllabusTopic]:
    for t in TOPICS:
        if t.slug == slug:
            return t
    return None
