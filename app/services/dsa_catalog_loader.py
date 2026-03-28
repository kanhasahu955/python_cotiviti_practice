"""Load DSA problem catalog from bundled JSON or optional HTTPS URL (no auth)."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from config.settings import settings


def _bundled_path() -> Path:
    return Path(__file__).resolve().parents[1] / "data" / "dsa_catalog.json"


def load_bundled_catalog() -> list[dict[str, Any]]:
    p = _bundled_path()
    if not p.exists():
        return []
    with p.open(encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list):
        return data
    if isinstance(data, dict) and "problems" in data:
        return list(data["problems"])
    return []


def fetch_catalog_from_url(url: str) -> tuple[list[dict[str, Any]], str | None]:
    if not url or not url.startswith("https://"):
        return [], "URL must be https://"
    req = urllib.request.Request(url, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return [], f"HTTP {e.code}"
    except urllib.error.URLError as e:
        return [], str(e.reason or e)
    except Exception as e:
        return [], str(e)

    if isinstance(data, list):
        return data, None
    if isinstance(data, dict) and "problems" in data:
        return list(data["problems"]), None
    return [], "JSON must be a list or {{\"problems\": [...]}}"


def get_extended_catalog() -> list[dict[str, Any]]:
    """Bundled + optional remote merge (remote overrides by id if same id)."""
    base = load_bundled_catalog()
    url = settings.dsa_catalog_url or ""
    if not url:
        return base
    remote, err = fetch_catalog_from_url(url)
    if err:
        return base
    seen = {p.get("id") for p in base if p.get("id")}
    for p in remote:
        pid = p.get("id")
        if pid and pid in seen:
            continue
        base.append(p)
        if pid:
            seen.add(pid)
    return base
