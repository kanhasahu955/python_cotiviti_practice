"""Lightweight static hints from source (not a real cyclomatic analysis)."""

from __future__ import annotations


def heuristic_complexity_score(source: str) -> int:
    """
    Rough 1–10 score from surface signals (loops, defs, nesting-ish patterns).
    Higher suggests more algorithmic structure in the snippet.
    """
    if not source or not source.strip():
        return 1
    s = source
    score = 1
    score += min(3, s.count("for ") + s.count("while "))
    score += min(2, s.count("def ") // 2)
    if "recursion" in s.lower() or s.count("def ") > 2:
        score += 1
    if "class " in s:
        score += 1
    if any(x in s for x in ("heapq", "bisect", "collections.", "deque", "defaultdict")):
        score += 1
    if any(x in s for x in ("try:", "except", "finally")):
        score += 1
    return max(1, min(10, score))


def batch_avg_complexity(sources: list[str]) -> float:
    if not sources:
        return 0.0
    return sum(heuristic_complexity_score(x) for x in sources) / len(sources)
