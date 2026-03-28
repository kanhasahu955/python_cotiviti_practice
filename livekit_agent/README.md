# LiveKit interview agent (voice)

Separate process from Streamlit. Access tokens from Streamlit include **`RoomAgentDispatch`** so LiveKit assigns this worker when you join a room. The name defaults to **`interview-agent`** (`LIVEKIT_VOICE_AGENT_NAME` in `.env` must match the worker’s `agent_name`).

## Modes (`LIVEKIT_AGENT_MODE`)

| Mode | When to use |
|------|----------------|
| **`realtime`** | OpenAI Realtime (`OPENAI_API_KEY`). |
| **`pipeline`** | LiveKit Cloud inference + Cartesia TTS (`OPENAI_API_KEY` + inference enabled). |
| **`gemini`** | **Google Gemini Live** native audio — set **`GOOGLE_API_KEY`**. Natural voices (Puck, Charon, Kore, …). |

### Gemini (matches LiveKit Gemini playground)

1. [Google AI Studio](https://aistudio.google.com/apikey) API key → `GOOGLE_API_KEY` in root `.env`.
2. Set `LIVEKIT_AGENT_MODE=gemini`. Keep **`GEMINI_VERTEXAI=false`** (or unset) when using preview models like `gemini-2.5-flash-native-audio-preview-12-2025` — Vertex is only for GCP Live model names.
3. The **`voice_client`** page sends model, voice, temperature, modalities, max tokens, and **instructions** as **participant metadata** when you connect — the agent reads them (no `.env` restart for those). Tokens must allow metadata updates (Streamlit mint includes this).
4. Optional `.env` defaults / overrides ([Gemini Live docs](https://docs.livekit.io/agents/models/realtime/plugins/gemini/)): `GEMINI_MODEL`, `GEMINI_VOICE`, `GEMINI_TEMPERATURE`, `GEMINI_MODALITIES`, `GEMINI_MAX_OUTPUT_TOKENS`, `GEMINI_INSTRUCTIONS`, or Vertex (`GEMINI_VERTEXAI`, `GOOGLE_APPLICATION_CREDENTIALS`, `GOOGLE_CLOUD_PROJECT`, `GOOGLE_CLOUD_LOCATION`).
5. From repo root: `pip install -r requirements.txt` then `make agent-dev`.

### Video interview (camera → Gemini)

The **voice client** publishes your webcam after you connect; the agent enables **`video_input`** on RoomIO so frames are sent to Gemini Live (JPEG over the Live API). Default **`LIVEKIT_GEMINI_VIDEO=1`** in `.env`; set **`LIVEKIT_GEMINI_VIDEO=0`** for audio-only. Restart **`make agent-dev`** after changing it.

### If you hear nothing or the agent never answers after you speak

1. Restart **`make agent-dev`** after pulling changes (the worker must use `generate_reply(..., input_modality="audio")` for native audio).
2. Gemini mode **always** pins RoomIO to the first human from `wait_for_participant()` so your mic is the one ingested (wrong participant was a common cause of “I speak, nothing happens”).
3. Try **`LIVEKIT_GEMINI_DISABLE_BVC=1`** if background voice cancellation seems to strip your mic audio.

### If the agent never joins the room

1. **`make agent-dev` running** with the same `LIVEKIT_*` project as the voice URL.  
2. **New token after code changes**: open Mock interview → **Open voice window** again (JWT embeds agent dispatch).  
3. If you renamed the agent, set **`LIVEKIT_VOICE_AGENT_NAME`** in `.env` to the same value in both Streamlit and the worker.

## Voice UI (playground-style)

`make voice-client` → open **Mock interview** in Streamlit → **Open voice window**.  
UI is modeled on the [LiveKit Gemini playground](https://github.com/livekit-examples/gemini-playground). With **Gemini mode**, sidebar + instructions apply live via metadata; `.env` is only for defaults and API keys.

## Requirements

Root `.env`: `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET`, plus `OPENAI_API_KEY` (OpenAI/pipeline) or `GOOGLE_API_KEY` (gemini).

## Install & run

```bash
pip install -r requirements.txt
make agent-dev
```

## Makefile

- `make agent-dev` — worker  
- `make voice-client` — static voice UI (`VOICE_CLIENT_ORIGIN` for Streamlit)
