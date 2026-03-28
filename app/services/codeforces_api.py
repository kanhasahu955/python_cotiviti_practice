"""Codeforces public API — no key required. https://codeforces.com/api/docs"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any


PROBLEMSET_URL = "https://codeforces.com/api/problemset.problems"


def fetch_problemset() -> tuple[dict[str, Any] | None, str | None]:
    """Returns (result dict with 'problems' and 'problemStatistics', error)."""
    req = urllib.request.Request(PROBLEMSET_URL, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            body = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return None, f"HTTP {e.code}"
    except urllib.error.URLError as e:
        return None, str(e.reason or e)
    except Exception as e:
        return None, str(e)

    if body.get("status") != "OK":
        return None, body.get("comment") or "Unknown API error"
    return body.get("result"), None


def _problem_to_entry(p: dict[str, Any]) -> dict[str, Any]:
    cid = p.get("contestId")
    idx = p.get("index")
    name = p.get("name") or "Problem"
    r = p.get("rating")
    url = f"https://codeforces.com/problemset/problem/{cid}/{idx}"
    starter = f'''# Codeforces {cid}{idx} — {name}
# Problem page: {url}
# Use stdin/stdout as in the official statement.

import sys

def solve() -> None:
    # TODO: read input and solve
    print(0)


if __name__ == "__main__":
    solve()
'''
    return {
        "source": "codeforces",
        "id": f"cf-{cid}-{idx}",
        "contest_id": cid,
        "index": idx,
        "title": f"CF {cid}{idx}: {name}",
        "name": name,
        "difficulty": str(r) if r is not None else "unrated",
        "tags": p.get("tags") or [],
        "rating": r,
        "url": url,
        "description": (
            f"**Codeforces** · rating `{r if r is not None else '—'}` · "
            f"tags: {', '.join((p.get('tags') or [])[:12])}"
        ),
        "starter_code": starter,
        "sample_input": "",
        "sample_output": "",
    }


def sample_problems_for_practice(
    *,
    min_rating: int = 800,
    max_rating: int = 2000,
    limit: int = 100,
    tags: list[str] | None = None,
) -> list[dict[str, Any]]:
    """Filter problemset by rating (when present) and optional tag substring match."""
    result, err = fetch_problemset()
    if err or not result:
        return []

    problems = result.get("problems") or []
    tags_l = [t.lower() for t in (tags or [])]
    out: list[dict[str, Any]] = []

    for p in problems:
        r = p.get("rating")
        if r is not None and (r < min_rating or r > max_rating):
            continue
        if tags_l:
            ptags = [str(x).lower() for x in (p.get("tags") or [])]
            if not any(t in ptags for t in tags_l):
                continue
        cid = p.get("contestId")
        idx = p.get("index")
        if cid is None or idx is None:
            continue
        out.append(_problem_to_entry(p))
        if len(out) >= limit:
            break

    return out
