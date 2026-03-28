"""AI mock interview, communication coaching, browser TTS, optional LiveKit token helper."""

from __future__ import annotations

import json
import textwrap
from urllib.parse import quote

import streamlit as st
import streamlit.components.v1 as components

from config.settings import settings
from services.ai_interview_service import (
    SYSTEM_MOCK,
    ai_available,
    build_opening_user_message,
    communication_feedback,
    run_chat,
)
from repositories.interview_verification_repository import InterviewVerificationRepository
from services.livekit_token_service import build_voice_capture_hash_suffix, livekit_configured, mint_access_token


def _tts_player(text: str, *, comp_key: str) -> None:
    """Client-side TTS via Web Speech API (no server key)."""
    safe = json.dumps((text or "")[:4500])
    # comp_key keeps iframe identity stable across reruns (Streamlit ≥1.33)
    kw = {"height": 52, "key": comp_key}
    try:
        components.html(
            f"""
        <div style="font-family:system-ui,sans-serif;margin:4px 0;">
          <button type="button" onclick="playTTS()" style="padding:6px 14px;border-radius:10px;border:1px solid rgba(56,189,248,0.45);
            background:linear-gradient(135deg,rgba(14,165,233,0.25),rgba(56,189,248,0.12));color:#e0f2fe;cursor:pointer;font-size:13px;">
            Read aloud
          </button>
          <script>
            function playTTS() {{
              const t = {safe};
              try {{
                window.speechSynthesis.cancel();
                const u = new SpeechSynthesisUtterance(t);
                u.rate = 1;
                u.lang = 'en-US';
                window.speechSynthesis.speak(u);
              }} catch (e) {{ console.error(e); }}
            }}
          </script>
        </div>
        """,
            **kw,
        )
    except TypeError:
        components.html(
            f"""
        <div style="font-family:system-ui,sans-serif;margin:4px 0;">
          <button type="button" onclick="playTTS()" style="padding:6px 14px;border-radius:10px;border:1px solid rgba(56,189,248,0.45);
            background:linear-gradient(135deg,rgba(14,165,233,0.25),rgba(56,189,248,0.12));color:#e0f2fe;cursor:pointer;font-size:13px;">
            Read aloud
          </button>
          <script>
            function playTTS() {{
              const t = {safe};
              try {{
                window.speechSynthesis.cancel();
                const u = new SpeechSynthesisUtterance(t);
                u.rate = 1;
                u.lang = 'en-US';
                window.speechSynthesis.speak(u);
              }} catch (e) {{ console.error(e); }}
            }}
          </script>
        </div>
        """,
            height=52,
        )


def render_mock_interview_tab(user_id: int, display_name: str) -> None:
    st.markdown(
        """
        <div class="analytics-hero glass-card-anim" style="margin-bottom:0.75rem;">
          <h2 class="analytics-title">Mock interview & communication</h2>
          <p class="analytics-sub">
            <strong>AI</strong> interviewer (OpenAI-compatible API) · <strong>Browser TTS</strong> for questions ·
            <strong>Coach</strong> feedback after each answer · <strong>DSA</strong> link for timed practice.
            <strong>LiveKit</strong> + <code>make voice-client</code> for ChatGPT-style voice in a new tab.
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if "mock_messages" not in st.session_state:
        st.session_state.mock_messages = []
    if "mock_last_feedback" not in st.session_state:
        st.session_state.mock_last_feedback = ""

    c1, c2, c3 = st.columns(3)
    with c1:
        focus = st.selectbox(
            "Interview focus",
            ["Behavioral (STAR)", "Technical (Python/backend)", "DSA (explain + complexity)", "Mixed"],
            key="mock_focus",
        )
    with c2:
        company = st.text_input("Company / context (optional)", placeholder="e.g. product SaaS", key="mock_co")
    with c3:
        role = st.text_input("Role (optional)", placeholder="e.g. Python backend", key="mock_role")

    b1, b2, b3 = st.columns([1, 1, 2])
    with b1:
        if st.button("Start / reset session", type="primary", key="mock_start"):
            st.session_state.mock_messages = []
            st.session_state.mock_last_feedback = ""
            if not ai_available():
                st.warning("Set **OPENAI_API_KEY** in `.env` to use the AI interviewer.")
            else:
                try:
                    msgs: list[dict[str, str]] = [
                        {"role": "system", "content": SYSTEM_MOCK},
                        {"role": "user", "content": build_opening_user_message(focus, company, role)},
                    ]
                    reply = run_chat(msgs)
                    msgs.append({"role": "assistant", "content": reply})
                    st.session_state.mock_messages = msgs
                    st.rerun()
                except Exception as e:
                    st.error(str(e))
    with b2:
        if st.button("Go to DSA lab", key="mock_dsa"):
            st.session_state.nav_page = "dsa"
            st.rerun()
    with b3:
        st.caption("Tip: use **DSA lab** for timed coding; use this page for narration & communication.")

    if not ai_available():
        st.info(
            textwrap.dedent(
                """
                **Offline mode** — add `OPENAI_API_KEY` to `.env` and restart.

                **What you get with a key**
                - Conversational mock interviewer (behavioral / technical / DSA verbal)
                - Short **communication coaching** after each of your answers
                - **Read aloud** on assistant messages (browser `speechSynthesis`)

                **LiveKit** — optional; generate a JWT below and join from a LiveKit-compatible client (not inside Streamlit).
                """
            )
        )

    msgs = st.session_state.mock_messages
    if msgs:
        for i, m in enumerate(msgs):
            if m["role"] == "system":
                continue
            with st.chat_message(m["role"]):
                st.markdown(m["content"])
                if m["role"] == "assistant":
                    _tts_player(m["content"], comp_key=f"tts_{user_id}_{i}")

    if st.session_state.mock_last_feedback:
        with st.expander("Communication coach — last answer", expanded=True):
            st.markdown(st.session_state.mock_last_feedback)

    if msgs and ai_available():
        if prompt := st.chat_input("Type your answer…"):
            try:
                prev_q = ""
                if len(msgs) >= 2 and msgs[-1]["role"] == "assistant":
                    prev_q = msgs[-1]["content"]
                msgs.append({"role": "user", "content": prompt})
                reply = run_chat(msgs)
                msgs.append({"role": "assistant", "content": reply})
                st.session_state.mock_messages = msgs
                if prev_q:
                    st.session_state.mock_last_feedback = communication_feedback(prev_q, prompt)
                st.rerun()
            except Exception as e:
                st.error(str(e))

    st.markdown("---")
    st.markdown("#### LiveKit: voice interview (ChatGPT-style)")
    st.caption(
        "Use a **separate browser tab** for real-time voice with the agent. "
        "Terminal 1: `make agent-dev` · Terminal 2: `make voice-client` · Then open the voice window below. "
        "Each voice link includes **agent dispatch** in the JWT — use **Open voice window** for a fresh token after changing `.env`. "
        "For **Gemini Live** voices (e.g. Puck), set `LIVEKIT_AGENT_MODE=gemini` and `GOOGLE_API_KEY`. "
        "For **Cartesia** TTS instead, use `LIVEKIT_AGENT_MODE=pipeline` (LiveKit inference). See `livekit_agent/README.md`."
    )
    if not livekit_configured():
        st.info("Set `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET` in `.env` to mint tokens and use voice.")
    else:
        r1, r2 = st.columns(2)
        with r1:
            room = st.text_input("Room name", value="interview-practice", key="lk_room")
            ident = st.text_input("Participant identity", value=f"user-{user_id}", key="lk_id")
        with r2:
            disp = st.text_input("Display name", value=display_name[:80], key="lk_name")
        b_tok, b_voice = st.columns(2)
        with b_tok:
            if st.button("Generate access token", key="lk_mint"):
                try:
                    jwt_s = mint_access_token(identity=ident, room=room, name=disp)
                    st.code(jwt_s, language="text")
                    st.markdown(f"**WebSocket URL:** `{settings.livekit_url.strip()}`")
                    st.caption("Or use **Open voice window** — no copy/paste needed.")
                except Exception as e:
                    st.error(str(e))
        with b_voice:
            try:
                jwt_s = mint_access_token(identity=ident, room=room, name=disp)
                lk = settings.livekit_url.strip()
                base = settings.voice_client_origin.rstrip("/")
                frag = f"url={quote(lk, safe='')}&token={quote(jwt_s, safe='')}"
                frag += build_voice_capture_hash_suffix(user_id)
                voice_url = f"{base}/index.html#{frag}"
                st.link_button(
                    "Open voice window (new tab)",
                    voice_url,
                    type="primary",
                    use_container_width=True,
                    help="Opens the Gemini voice UI in a new browser tab (real navigation, not a pop-up).",
                )
                with st.expander("If the new tab has no URL/token, paste this link in the address bar"):
                    st.code(voice_url, language="text")
                    st.caption("Some browsers shorten very long links; pasting the full URL fixes empty fields.")
            except Exception as e:
                st.error(str(e))
        secret_on = bool((settings.interview_capture_secret or "").strip())
        st.caption(
            "**ID capture & database:** run **`make interview-capture-api`** (port 8777) and set **`INTERVIEW_CAPTURE_SECRET`** in `.env`. "
            "The voice link then includes a signed `vuid` so the browser can POST PAN/Aadhaar screenshots to your MySQL."
        )
        if not secret_on:
            st.warning("Add **INTERVIEW_CAPTURE_SECRET** to `.env` so the voice page can save verification rows.")
        rows = InterviewVerificationRepository.list_for_user(user_id, limit=20)
        if rows:
            with st.expander("Recent verification captures (this account)", expanded=False):
                for r in rows:
                    st.markdown(
                        f"**#{r.id}** · {r.candidate_name} · _{r.verification_status}_ · {r.created_at}  \n"
                        f"`{r.screenshot_path or '—'}`"
                    )
        st.caption(
            f"Serves **`{settings.voice_client_origin}/index.html`** — run **`make voice-client`** first "
            f"(port must match `VOICE_CLIENT_ORIGIN` / `VOICE_CLIENT_PORT` in `.env`)."
        )
