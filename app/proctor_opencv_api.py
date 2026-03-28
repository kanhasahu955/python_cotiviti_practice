"""
Server-side OpenCV proctoring over WebSocket.

Run: `make proctor-opencv-api` (default ws://127.0.0.1:8778/ws/proctor)

Protocol: client sends binary JPEG bytes; server replies with JSON:
  { "ok", "brightness", "face_count", "motion", "warnings": [...], "ts" }

Voice UI captures periodic frames from the local camera and merges results with browser OpenCV.js.
"""

from __future__ import annotations

import time
from typing import Any

import numpy as np
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from config.logging_config import setup_logging
from config.settings import settings

logger = setup_logging("proctor_opencv", settings.log_level, settings.log_format)

try:
    import cv2
except ImportError:  # pragma: no cover
    cv2 = None  # type: ignore

_MAX_JPEG_BYTES = 4 * 1024 * 1024
_WS_PREV_GRAY: dict[int, np.ndarray | None] = {}
_FACE_CASCADE: Any = None


def _get_face_cascade():
    global _FACE_CASCADE
    if cv2 is None:
        return None
    if _FACE_CASCADE is None:
        path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        _FACE_CASCADE = cv2.CascadeClassifier(path)
        if _FACE_CASCADE.empty():
            _FACE_CASCADE = None
    return _FACE_CASCADE


def analyze_bgr(img: np.ndarray, prev_gray: np.ndarray | None) -> tuple[dict[str, Any], np.ndarray]:
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    brightness = float(gray.mean())

    motion = 0.0
    if prev_gray is not None and prev_gray.shape == gray.shape:
        diff = cv2.absdiff(gray, prev_gray)
        motion = float(diff.mean())

    face_count = 0
    cascade = _get_face_cascade()
    if cascade is not None:
        faces = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4, minSize=(36, 36))
        face_count = int(len(faces))

    warnings: list[str] = []
    if brightness < 38:
        warnings.append("server_very_dark")
    elif brightness < 58:
        warnings.append("server_dim")
    if face_count > 1:
        warnings.append("server_multiple_faces")

    result: dict[str, Any] = {
        "ok": True,
        "brightness": round(brightness, 1),
        "face_count": face_count,
        "motion": round(motion, 2),
        "warnings": warnings,
        "ts": int(time.time() * 1000),
    }
    return result, gray.copy()


app = FastAPI(title="AutoForge proctor OpenCV WS", version="1.0.0")


@app.on_event("startup")
def _proctor_startup() -> None:
    logger.info("Proctor OpenCV API startup (opencv=%s)", cv2 is not None)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict:
    return {"ok": True, "opencv": cv2 is not None, "cascade": _get_face_cascade() is not None}


@app.websocket("/ws/proctor")
async def proctor_ws(websocket: WebSocket) -> None:
    await websocket.accept()
    wid = id(websocket)
    _WS_PREV_GRAY[wid] = None
    try:
        while True:
            data = await websocket.receive_bytes()
            if len(data) > _MAX_JPEG_BYTES:
                await websocket.send_json(
                    {"ok": False, "error": "frame_too_large", "ts": int(time.time() * 1000)},
                )
                continue
            if cv2 is None:
                await websocket.send_json(
                    {"ok": False, "error": "opencv_not_installed", "ts": int(time.time() * 1000)},
                )
                continue

            arr = np.frombuffer(data, dtype=np.uint8)
            img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
            if img is None:
                await websocket.send_json(
                    {"ok": False, "error": "jpeg_decode_failed", "ts": int(time.time() * 1000)},
                )
                continue

            prev = _WS_PREV_GRAY.get(wid)
            result, next_gray = analyze_bgr(img, prev)
            _WS_PREV_GRAY[wid] = next_gray
            await websocket.send_json(result)
    except WebSocketDisconnect:
        pass
    finally:
        _WS_PREV_GRAY.pop(wid, None)
