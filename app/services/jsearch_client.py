"""Optional JSearch (RapidAPI) client — aggregated job postings (not affiliated with Naukri/Glassdoor)."""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


def fetch_jsearch_jobs(
    *,
    query: str,
    api_key: str,
    api_host: str,
    page: int = 1,
) -> tuple[list[dict[str, Any]], str | None]:
    """
    Returns (jobs, error_message). Jobs are dicts with keys like job_title, employer_name,
    job_description, job_apply_link, job_city, job_employment_type (API-dependent).
    """
    if not api_key or not api_host:
        return [], None
    params = urllib.parse.urlencode(
        {
            "query": query,
            "page": str(page),
            "num_pages": "1",
        }
    )
    url = f"https://{api_host}/search?{params}"
    req = urllib.request.Request(
        url,
        headers={
            "X-RapidAPI-Key": api_key,
            "X-RapidAPI-Host": api_host,
        },
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return [], f"API HTTP {e.code}: {e.reason}"
    except urllib.error.URLError as e:
        return [], str(e.reason or e)
    except Exception as e:
        return [], str(e)

    rows = raw.get("data")
    if not isinstance(rows, list):
        return [], raw.get("message") or "Unexpected API response"
    return rows, None
