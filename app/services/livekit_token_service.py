"""Optional LiveKit access tokens (JWT) for external WebRTC clients — not embedded in Streamlit."""

from __future__ import annotations

import hashlib
import hmac
import time
from urllib.parse import quote

from config.settings import settings


def livekit_configured() -> bool:
    return bool(
        settings.livekit_url.strip()
        and settings.livekit_api_key.strip()
        and settings.livekit_api_secret.strip()
    )


def mint_access_token(*, identity: str, room: str, name: str = "") -> str:
    """
    Create a short-lived JWT for joining a LiveKit room (voice/video).
    Use with LiveKit clients (JS/React/Electron), not inside Streamlit directly.
    """
    if not livekit_configured():
        raise ValueError("Set LIVEKIT_URL, LIVEKIT_API_KEY, LIVEKIT_API_SECRET in .env")

    try:
        from livekit import api
    except ImportError as e:
        raise RuntimeError("Install livekit-api: pip install livekit-api") from e

    grant = api.VideoGrants(
        room_join=True,
        room=room,
        can_publish=True,
        can_subscribe=True,
        can_update_own_metadata=True,
    )
    # LiveKit Cloud often requires this so an agent job is created when the user joins.
    # Must match @server.rtc_session(agent_name=...) in livekit_agent/agent_worker.py.
    from livekit.protocol.agent_dispatch import RoomAgentDispatch
    from livekit.protocol.room import RoomConfiguration

    agent_name = settings.livekit_voice_agent_name or "interview-agent"
    room_cfg = RoomConfiguration()
    dispatch = room_cfg.agents.add()
    dispatch.agent_name = agent_name
    dispatch.metadata = ""

    t = (
        api.AccessToken(settings.livekit_api_key.strip(), settings.livekit_api_secret.strip())
        .with_identity(identity[:120])
        .with_name(name or identity)
        .with_grants(grant)
        .with_room_config(room_cfg)
    )
    return t.to_jwt()


def build_voice_capture_hash_suffix(user_id: int) -> str:
    """
    Append to voice_client URL hash so the browser can POST signed verification captures.
    Empty if INTERVIEW_CAPTURE_SECRET is unset.
    """
    secret = (settings.interview_capture_secret or "").strip()
    if not secret:
        return ""
    ts = str(int(time.time()))
    msg = f"{int(user_id)}:{ts}"
    sig = hmac.new(secret.encode(), msg.encode(), hashlib.sha256).hexdigest()
    return f"&vuid={int(user_id)}&vts={quote(ts, safe='')}&vsig={quote(sig, safe='')}"
