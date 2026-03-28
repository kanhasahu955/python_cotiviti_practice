"""
POST /api/interview/verification — save proctoring ID capture + screenshot.

Run from repo root: `make interview-capture-api` (default http://127.0.0.1:8777)

Voice client posts multipart form with HMAC-signed user id (Streamlit appends &vuid=&vts=&vsig= to the hash).

Set INTERVIEW_CAPTURE_SECRET in `.env` (same value when minting voice links from Streamlit).
"""

from __future__ import annotations

import hashlib
import hmac
import re
import time
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from config.logging_config import setup_logging
from config.settings import settings

logger = setup_logging("interview_capture", settings.log_level, settings.log_format)
from database.engine import init_db
from models.interview_verification import InterviewVerification
from repositories.interview_verification_repository import InterviewVerificationRepository

_MAX_AGE_SEC = 86400 * 2
_SAFE_NAME = re.compile(r"[^a-zA-Z0-9._-]+")


def _verify_capture_hmac(user_id: int, ts_str: str, sig: str) -> None:
    secret = (settings.interview_capture_secret or "").strip()
    if not secret:
        raise HTTPException(503, "INTERVIEW_CAPTURE_SECRET not configured on server")
    try:
        ts = int(ts_str)
    except ValueError:
        raise HTTPException(400, "Invalid vts")
    if abs(int(time.time()) - ts) > _MAX_AGE_SEC:
        raise HTTPException(401, "Signature expired — open a fresh voice link from Streamlit")
    msg = f"{user_id}:{ts_str}".encode()
    expected = hmac.new(secret.encode(), msg, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, (sig or "").strip()):
        raise HTTPException(401, "Invalid signature")


app = FastAPI(title="AutoForge interview capture API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def _startup() -> None:
    logger.info("Interview capture API starting (db init)")
    init_db()


@app.get("/api/health")
def health() -> dict:
    return {"ok": True}


@app.post("/api/interview/verification")
async def save_verification(
    user_id: int = Form(...),
    vts: str = Form(...),
    vsig: str = Form(...),
    candidate_name: str = Form(...),
    address: str = Form(""),
    profile_summary: str = Form(""),
    latitude: str = Form(""),
    longitude: str = Form(""),
    location_label: str = Form(""),
    verification_status: str = Form("id_captured"),
    id_document_type: str = Form(""),
    proctoring_notes_json: str = Form(""),
    image: UploadFile = File(...),
) -> dict:
    _verify_capture_hmac(user_id, vts, vsig)

    raw = await image.read()
    if len(raw) > 12_000_000:
        raise HTTPException(413, "Image too large")

    cap_dir = Path(settings.interview_captures_dir)
    cap_dir.mkdir(parents=True, exist_ok=True)

    ext = ".jpg"
    if image.content_type and "png" in image.content_type:
        ext = ".png"
    fname = f"u{user_id}_{int(time.time())}{ext}"
    safe = _SAFE_NAME.sub("_", fname)
    path = cap_dir / safe
    path.write_bytes(raw)

    lat = lon = None
    if latitude.strip():
        try:
            lat = float(latitude)
        except ValueError:
            pass
    if longitude.strip():
        try:
            lon = float(longitude)
        except ValueError:
            pass

    row = InterviewVerification(
        user_id=user_id,
        candidate_name=candidate_name.strip()[:256] or "Unknown",
        address=address.strip()[:1024] or None,
        profile_summary=profile_summary.strip()[:4096] or None,
        latitude=lat,
        longitude=lon,
        location_label=location_label.strip()[:512] or None,
        verification_status=(verification_status or "id_captured").strip()[:64],
        id_document_type=(id_document_type or "").strip()[:32] or None,
        screenshot_path=str(path.resolve()),
        proctoring_notes_json=(proctoring_notes_json or "")[:8192] or None,
    )
    saved = InterviewVerificationRepository.create(row)
    return {"id": saved.id, "screenshot_path": saved.screenshot_path}
