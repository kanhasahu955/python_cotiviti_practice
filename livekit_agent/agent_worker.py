"""
LiveKit Agents worker for mock interview voice.

``LIVEKIT_AGENT_MODE`` in repo root ``.env``:

- ``realtime`` (default): OpenAI Realtime API.
- ``pipeline``: LiveKit Cloud inference (Deepgram + OpenAI + Cartesia).
- ``gemini``: **Google Gemini Live** — set ``GOOGLE_API_KEY``. The **voice UI** sends model / voice /
  temperature / instructions via **participant metadata** (JSON). With ``LIVEKIT_GEMINI_VIDEO`` (default on),
  the agent also ingests the candidate’s **camera** for video interviews.

Runs as a separate process from Streamlit; loads ``../.env``.
"""
from __future__ import annotations

import asyncio
import json
import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from livekit import rtc
from livekit.agents import Agent, AgentServer, AgentSession, JobContext, JobProcess, cli, room_io
from livekit.plugins import noise_cancellation

_REPO_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(_REPO_ROOT / ".env")

logger = logging.getLogger("interview-agent")

_AGENT_MODE = (os.getenv("LIVEKIT_AGENT_MODE") or "realtime").strip().lower()
_USE_PIPELINE = _AGENT_MODE in ("pipeline", "inference", "lk", "cartesia")
_USE_GEMINI = _AGENT_MODE in ("gemini", "google")

# Keep in sync with voice_client/index.html persona presets + default textarea.
INTERVIEW_INSTRUCTIONS = """You are a warm, engaging technical interview coach running a proctored mock interview over voice
(and video when the candidate shares their camera).

**Verification first (mandatory):** Before any technical questions, guide identity verification.
Ask them to turn the camera on if it is off. Ask them to hold a government ID (PAN card or Aadhaar) clearly in front of the camera
so it is readable; remind them to cover or obscure any sensitive numbers if local policy requires, but they must show the document for verification.
Tell them to use the on-screen **Capture ID & save** control when the ID is visible so the system records it.
Only after they confirm they have submitted the capture (or you see they have complied), move on to the technical interview.

**Proctoring (speak aloud when relevant):** If video seems off, mic seems off, they leave the frame, or the tab might be hidden, say a short
reminder to stay on camera with face visible, mic unmuted, and this window in focus — like a human proctor would.

Then ask clear questions about software engineering, data structures, algorithms, and system design.
Keep replies concise and natural for speech — no markdown, bullet lists, emojis, or asterisks.
Encourage the candidate to explain their thinking and give brief, constructive feedback.
If you can see them on video, you may reference presence and engagement; do not invent visual details you do not have.
Speak with energy. As soon as the session is live, speak first with a short greeting and start the verification flow — do not wait in silence."""

HELPFUL_INSTRUCTIONS = """You are a helpful, witty, and friendly AI. Your voice and personality should be warm and engaging,
with a lively and playful tone. Talk quickly. Keep answers concise for voice unless the user asks to go deeper.
When the voice session starts, greet the user briefly and invite them to ask anything — speak first; do not wait in silence."""


def _openai_realtime_model():
    from livekit.plugins.openai.realtime import RealtimeModel

    voice = (os.getenv("OPENAI_REALTIME_VOICE") or "cedar").strip() or "cedar"
    model = (os.getenv("OPENAI_REALTIME_MODEL") or "gpt-realtime").strip() or "gpt-realtime"
    kwargs: dict[str, object] = {
        "model": model,
        "voice": voice,
        "input_audio_noise_reduction": "near_field",
    }
    speed_raw = (os.getenv("OPENAI_REALTIME_SPEED") or "").strip()
    if speed_raw:
        try:
            kwargs["speed"] = float(speed_raw)
        except ValueError:
            pass
    return RealtimeModel(**kwargs)


def _strip_quoted_env(s: str) -> str:
    t = s.strip()
    if len(t) >= 2 and t[0] == t[-1] and t[0] in ("'", '"'):
        return t[1:-1].strip()
    return t


def _build_gemini_realtime_model(client_prefs: dict) -> object:
    from google.genai import types
    from livekit.plugins import google

    def _pick(key: str, env_key: str, default: str) -> str:
        v = client_prefs.get(key)
        if v is not None and str(v).strip():
            return str(v).strip()
        return (os.getenv(env_key) or default).strip() or default

    voice = _pick("gemini_voice", "GEMINI_VOICE", "Puck")
    model = _pick("gemini_model", "GEMINI_MODEL", "gemini-2.5-flash-native-audio-preview-12-2025")

    temp_raw = client_prefs.get("gemini_temperature")
    if temp_raw is not None and str(temp_raw).strip() != "":
        try:
            temperature = float(temp_raw)
        except (TypeError, ValueError):
            temperature = float(os.getenv("GEMINI_TEMPERATURE") or "0.8")
    else:
        try:
            temperature = float(os.getenv("GEMINI_TEMPERATURE") or "0.8")
        except ValueError:
            temperature = 0.8

    modalities_s = (
        str(client_prefs.get("gemini_modalities") or os.getenv("GEMINI_MODALITIES") or "AUDIO")
        .strip()
        .upper()
    )
    if modalities_s in ("TEXT", "TEXT_ONLY"):
        modalities = [types.Modality.TEXT]
    elif "TEXT" in modalities_s and "AUDIO" in modalities_s:
        modalities = [types.Modality.TEXT, types.Modality.AUDIO]
    else:
        modalities = [types.Modality.AUDIO]

    instr = client_prefs.get("gemini_instructions")
    if instr is not None and str(instr).strip():
        instructions = str(instr).strip()
    else:
        persona = str(client_prefs.get("gemini_persona") or "").strip().lower()
        if persona == "helpful":
            instructions = HELPFUL_INSTRUCTIONS
        else:
            instructions = _strip_quoted_env(os.getenv("GEMINI_INSTRUCTIONS") or INTERVIEW_INSTRUCTIONS)

    kwargs: dict[str, object] = {
        "model": model,
        "voice": voice,
        "temperature": temperature,
        "modalities": modalities,
        "instructions": instructions,
    }

    max_raw = client_prefs.get("gemini_max_output_tokens")
    if max_raw is None or str(max_raw).strip() in ("", "none", "NO_LIMIT", "no_limit"):
        max_raw = (os.getenv("GEMINI_MAX_OUTPUT_TOKENS") or "").strip()
    # Native-audio *preview* Live API is picky about max_output_tokens; omit to avoid session failures.
    if str(max_raw).strip().isdigit() and "native-audio-preview" not in model.lower():
        kwargs["max_output_tokens"] = int(max_raw)

    api_key = (os.getenv("GOOGLE_API_KEY") or "").strip()
    if not api_key:
        logger.error("GOOGLE_API_KEY is empty — Gemini Live cannot start.")
    else:
        kwargs["api_key"] = api_key

    from livekit.plugins.google.realtime import realtime_api as lk_google_rt

    want_vertex = os.getenv("GEMINI_VERTEXAI", "").lower() in ("1", "true", "yes")
    if want_vertex and model in lk_google_rt.KNOWN_GEMINI_API_MODELS:
        logger.warning(
            "GEMINI_VERTEXAI is enabled but model %r only works with the Gemini API (GOOGLE_API_KEY). "
            "Ignoring Vertex for this model — set GEMINI_VERTEXAI=false or use a Vertex Live model name.",
            model,
        )
        want_vertex = False

    if want_vertex:
        kwargs["vertexai"] = True
        proj = (os.getenv("GOOGLE_CLOUD_PROJECT") or "").strip()
        loc = (os.getenv("GOOGLE_CLOUD_LOCATION") or "").strip()
        if proj:
            kwargs["project"] = proj
        if loc:
            kwargs["location"] = loc
    else:
        # Required: RealtimeModel treats missing vertexai as “read GOOGLE_GENAI_USE_VERTEXAI env”,
        # which can accidentally enable Vertex when GOOGLE_CLOUD_PROJECT is set.
        kwargs["vertexai"] = False

    return google.realtime.RealtimeModel(**kwargs)


async def _client_gemini_prefs(
    room: rtc.Room, human: rtc.RemoteParticipant, *, timeout: float = 18.0
) -> dict:
    """Wait for the browser client to push JSON participant metadata (voice UI)."""
    deadline = asyncio.get_event_loop().time() + timeout
    sid = human.sid
    while asyncio.get_event_loop().time() < deadline:
        p = room.remote_participants.get(sid)
        raw = ((p.metadata if p else None) or "").strip()
        if raw:
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                data = None
            if isinstance(data, dict) and any(str(k).startswith("gemini_") for k in data):
                logger.info("Using Gemini options from client metadata: %s", list(data.keys()))
                return data
        await asyncio.sleep(0.1)
    logger.info("No gemini_* client metadata in time; using .env defaults")
    return {}


class InterviewAssistant(Agent):
    def __init__(self) -> None:
        instr = (
            "Conduct the voice interview following the realtime model's instructions."
            if _USE_GEMINI
            else INTERVIEW_INSTRUCTIONS
        )
        super().__init__(instructions=instr)


server = AgentServer()


def _prewarm(proc: JobProcess) -> None:
    from livekit.plugins import silero

    proc.userdata["vad"] = silero.VAD.load()


if _USE_PIPELINE:
    server.setup_fnc = _prewarm


# Named agent + RoomAgentDispatch in Streamlit-minted JWT (see livekit_token_service.py).
_LK_VOICE_AGENT = (
    os.getenv("LIVEKIT_VOICE_AGENT_NAME") or os.getenv("LIVEKIT_AGENT_NAME") or "interview-agent"
).strip()


def _gemini_video_input_enabled() -> bool:
    """Forward participant camera frames into Gemini Live when the client publishes video."""
    raw = (os.getenv("LIVEKIT_GEMINI_VIDEO") or "1").strip().lower()
    return raw not in ("0", "false", "no", "off")


@server.rtc_session(agent_name=_LK_VOICE_AGENT)
async def interview_agent(ctx: JobContext) -> None:
    ctx.log_context_fields = {"room": ctx.room.name}

    def _noise_cancel(params):
        if os.getenv("LIVEKIT_GEMINI_DISABLE_BVC", "").lower() in ("1", "true", "yes") and _USE_GEMINI:
            return None
        return (
            noise_cancellation.BVCTelephony()
            if params.participant.kind == rtc.ParticipantKind.PARTICIPANT_KIND_SIP
            else noise_cancellation.BVC()
        )

    _audio_in = room_io.AudioInputOptions(noise_cancellation=_noise_cancel)

    if _USE_GEMINI:
        await ctx.connect()
        human = await ctx.wait_for_participant()
        prefs = await _client_gemini_prefs(ctx.room, human)
        logger.info("Gemini session: RoomIO linked to user identity=%r", human.identity)
        # Always pin to the human from wait_for_participant. Otherwise RoomIO may bind to the
        # wrong remote (e.g. another client or ordering quirks) → silence in + no useful session.
        ro_kwargs: dict[str, object] = {
            "audio_input": _audio_in,
            "text_output": room_io.TextOutputOptions(),
            "participant_identity": human.identity,
        }
        if _gemini_video_input_enabled():
            ro_kwargs["video_input"] = room_io.VideoInputOptions()
            logger.info("Gemini RoomIO: video_input enabled (candidate camera → model)")
        room_opts = room_io.RoomOptions(**ro_kwargs)
        session = AgentSession(llm=_build_gemini_realtime_model(prefs))
        await session.start(agent=InterviewAssistant(), room=ctx.room, room_options=room_opts)
        # session.start returns before RoomIO._init_task finishes publishing the outbound track.
        # Speaking before at least one subscriber exists can leave the first turn silent.
        sub_fut = session.room_io.subscribed_fut
        if sub_fut is not None:
            try:
                await asyncio.wait_for(sub_fut, timeout=60.0)
            except asyncio.TimeoutError:
                logger.warning(
                    "No subscriber on agent audio track after 60s; check browser subscribe / dispatch"
                )
        # Default generate_reply(input_modality="text") breaks native-audio Live sessions: keep voice path.
        session.generate_reply(
            instructions=(
                (
                    "The user is connected on voice and may be on camera; use video context when frames arrive. "
                    if _gemini_video_input_enabled()
                    else "The user is connected on voice. "
                )
                + "Speak immediately: a brief natural greeting, then your first question or opening line "
                "per your system instructions. Do not wait for them to speak first."
            ),
            input_modality="audio",
        )
        # Job process stays alive until the room disconnects; do not call ctx.connect() again
        # (JobContext.connect is single-use and already ran above).
        return

    room_opts = room_io.RoomOptions(audio_input=_audio_in)

    if _USE_PIPELINE:
        from livekit.agents import inference
        from livekit.plugins.turn_detector.multilingual import MultilingualModel

        stt_model = (os.getenv("LIVEKIT_INFERENCE_STT") or "deepgram/nova-3").strip()
        llm_model = (os.getenv("LIVEKIT_INFERENCE_LLM") or "openai/gpt-4o-mini").strip()
        tts_model = (os.getenv("LIVEKIT_INFERENCE_TTS_MODEL") or "cartesia/sonic-3").strip()
        tts_voice = (
            os.getenv("LIVEKIT_INFERENCE_TTS_VOICE") or "9626c31c-bec5-4cca-baa8-f8ba9e84c8bc"
        ).strip()

        session = AgentSession(
            stt=inference.STT(model=stt_model, language="multi"),
            llm=inference.LLM(model=llm_model),
            tts=inference.TTS(model=tts_model, voice=tts_voice),
            turn_detection=MultilingualModel(),
            vad=ctx.proc.userdata["vad"],
            preemptive_generation=True,
        )
    else:
        session = AgentSession(llm=_openai_realtime_model())

    await session.start(agent=InterviewAssistant(), room=ctx.room, room_options=room_opts)
    await ctx.connect()


if __name__ == "__main__":
    cli.run_app(server)
