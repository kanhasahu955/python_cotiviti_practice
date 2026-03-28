"""
Central logging setup for Streamlit, FastAPI workers, and CLI tools.

Set LOG_LEVEL (DEBUG, INFO, WARNING, ERROR) and LOG_FORMAT (text | json) via environment.
"""

from __future__ import annotations

import json
import logging
import os
import sys
from datetime import datetime, timezone
from typing import Any


class _JsonFormatter(logging.Formatter):
    """One JSON object per line (good for log aggregators)."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
        }
        if record.exc_info:
            payload["exc_info"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False)


def setup_logging(
    name: str | None = None,
    level: str | None = None,
    log_format: str | None = None,
) -> logging.Logger:
    """
    Configure root logger once (idempotent). Returns a named logger for the caller.
    """
    lvl = (level or os.getenv("LOG_LEVEL", "INFO")).upper()
    fmt = (log_format or os.getenv("LOG_FORMAT", "text")).lower().strip()
    numeric = getattr(logging, lvl, logging.INFO)

    root = logging.getLogger()
    if getattr(root, "_autoforge_logging_configured", False):
        return logging.getLogger(name or __name__)

    root.setLevel(numeric)
    root.handlers.clear()

    handler = logging.StreamHandler(sys.stderr)
    handler.setLevel(numeric)

    if fmt == "json":
        handler.setFormatter(_JsonFormatter())
    else:
        handler.setFormatter(
            logging.Formatter(
                "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            )
        )

    root.addHandler(handler)
    root._autoforge_logging_configured = True  # type: ignore[attr-defined]

    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)

    return logging.getLogger(name or __name__)
