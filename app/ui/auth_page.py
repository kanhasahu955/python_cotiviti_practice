"""Login and registration — PBKDF2-hashed passwords per user."""

from __future__ import annotations

import html

import streamlit as st

from config.settings import settings
from repositories.user_repository import UserRepository


def _ambient_markup() -> str:
    return """
<div class="auth-ambient" aria-hidden="true">
  <div class="auth-orb auth-o1"></div>
  <div class="auth-orb auth-o2"></div>
  <div class="auth-orb auth-o3"></div>
  <div class="auth-grid"></div>
</div>
"""


def _hero_markup(app_name: str) -> str:
    safe = html.escape(app_name)
    return f"""
<div class="auth-hero">
  <p class="auth-eyebrow"><span class="auth-eyebrow-dot"></span> AutoForge · interview prep studio</p>
  <h1 class="auth-headline">{safe}</h1>
  <p class="auth-gradient-tagline">Python · DSA · runs that stick with you</p>
  <p class="auth-lead">
    Workspace, runs, and analytics — private to <strong>your</strong> account.
  </p>
  <div class="auth-pills">
    <span class="auth-pill">Live runner</span>
    <span class="auth-pill">DSA lab</span>
    <span class="auth-pill">Analytics</span>
  </div>
</div>
"""


def render_login() -> None:
    st.markdown(_ambient_markup(), unsafe_allow_html=True)

    _, mid, _ = st.columns([1, 1.35, 1], gap="medium")

    with mid:
        st.markdown(_hero_markup(settings.app_name), unsafe_allow_html=True)

        st.markdown('<p class="auth-form-label">Account</p>', unsafe_allow_html=True)

        mode = st.radio(
            "auth_mode",
            ["Sign in", "Create account"],
            horizontal=True,
            label_visibility="collapsed",
            key="auth_mode_radio",
        )

        if mode == "Sign in":
            with st.form("login_form", clear_on_submit=False):
                st.markdown('<p class="auth-field-hint">Username</p>', unsafe_allow_html=True)
                username = st.text_input(
                    "login_username",
                    label_visibility="collapsed",
                    placeholder="e.g. alex_c",
                    key="login_user",
                )
                st.markdown('<p class="auth-field-hint">Password</p>', unsafe_allow_html=True)
                password = st.text_input(
                    "login_password",
                    label_visibility="collapsed",
                    type="password",
                    placeholder="••••••••",
                    key="login_pass",
                )
                submitted = st.form_submit_button("Continue →", type="primary", use_container_width=True)
            if submitted:
                user = UserRepository.verify_login(username, password)
                if user:
                    st.session_state.user_id = user.id
                    st.session_state.user_display = user.display_name
                    st.rerun()
                else:
                    st.markdown(
                        '<div class="auth-alert auth-alert-error">Invalid username or password.</div>',
                        unsafe_allow_html=True,
                    )
        else:
            with st.form("register_form", clear_on_submit=False):
                st.markdown('<p class="auth-field-hint">Username</p>', unsafe_allow_html=True)
                nu = st.text_input(
                    "reg_username",
                    label_visibility="collapsed",
                    placeholder="letters, numbers, underscore",
                    key="reg_user",
                )
                st.markdown('<p class="auth-field-hint">Display name</p>', unsafe_allow_html=True)
                dn = st.text_input(
                    "reg_display_name",
                    label_visibility="collapsed",
                    placeholder="How we greet you",
                    key="reg_dn",
                )
                st.markdown('<p class="auth-field-hint">Password (8+ characters)</p>', unsafe_allow_html=True)
                p1 = st.text_input(
                    "reg_password",
                    label_visibility="collapsed",
                    type="password",
                    placeholder="••••••••",
                    key="reg_p1",
                )
                st.markdown('<p class="auth-field-hint">Confirm password</p>', unsafe_allow_html=True)
                p2 = st.text_input(
                    "reg_password_confirm",
                    label_visibility="collapsed",
                    type="password",
                    placeholder="••••••••",
                    key="reg_p2",
                )
                reg_sub = st.form_submit_button("Create account →", type="primary", use_container_width=True)
            if reg_sub:
                if p1 != p2:
                    st.markdown(
                        '<div class="auth-alert auth-alert-error">Passwords do not match.</div>',
                        unsafe_allow_html=True,
                    )
                else:
                    uid, err = UserRepository.register_new_user(nu, p1, dn)
                    if err:
                        st.markdown(
                            f'<div class="auth-alert auth-alert-error">{html.escape(err)}</div>',
                            unsafe_allow_html=True,
                        )
                    else:
                        user = UserRepository.get_by_id(uid) if uid else None
                        if user:
                            st.session_state.user_id = user.id
                            st.session_state.user_display = user.display_name
                            st.success("Welcome — signed in.")
                            st.rerun()

        st.markdown(
            """
            <div class="auth-demo-hint">
              <span class="auth-demo-icon">ⓘ</span>
              <span><strong>Try it:</strong> <code>demo</code> / <code>demo123</code>
              if the DB was seeded empty on first boot.</span>
            </div>
            """,
            unsafe_allow_html=True,
        )


def inject_login_css() -> str:
    return """
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet" />

<style>
section[data-testid="stSidebar"],
[data-testid="collapsedControl"] {
  display: none !important;
}

[data-testid="stAppViewContainer"] .main {
  position: relative;
  z-index: 1;
}

/* Center auth vertically; stack is one flex column of block children */
[data-testid="stAppViewContainer"] .main .block-container {
  min-height: calc(100dvh - 3rem) !important;
  display: flex !important;
  flex-direction: column !important;
  align-items: center !important;
  justify-content: center !important;
  padding: clamp(0.75rem, 3vh, 2rem) 1rem 1.5rem !important;
  max-width: 100% !important;
  box-sizing: border-box !important;
}

/* Center the main auth column row (ambient markdown is sibling; this targets the 3-col layout) */
[data-testid="stAppViewContainer"] .main .block-container [data-testid="stHorizontalBlock"] {
  width: 100%;
  max-width: 560px;
  margin-left: auto !important;
  margin-right: auto !important;
  justify-content: center !important;
}
[data-testid="stAppViewContainer"] .main .block-container [data-testid="stHorizontalBlock"] > div[data-testid="column"] {
  max-width: 100% !important;
}

.auth-ambient {
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 0;
  overflow: hidden;
}
.auth-grid {
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(148, 163, 184, 0.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(148, 163, 184, 0.03) 1px, transparent 1px);
  background-size: 48px 48px;
  mask-image: radial-gradient(ellipse 80% 70% at 50% 45%, black 25%, transparent 72%);
}
.auth-orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  opacity: 0.5;
  animation: auth-float 18s ease-in-out infinite;
}
.auth-o1 {
  width: min(42vw, 420px);
  height: min(42vw, 420px);
  background: radial-gradient(circle, rgba(56, 189, 248, 0.45) 0%, transparent 70%);
  top: -8%;
  right: -5%;
}
.auth-o2 {
  width: min(50vw, 520px);
  height: min(50vw, 520px);
  background: radial-gradient(circle, rgba(167, 139, 250, 0.38) 0%, transparent 70%);
  bottom: -15%;
  left: -12%;
  animation-delay: -6s;
}
.auth-o3 {
  width: min(35vw, 360px);
  height: min(35vw, 360px);
  background: radial-gradient(circle, rgba(34, 211, 238, 0.25) 0%, transparent 70%);
  top: 42%;
  left: 35%;
  animation-delay: -12s;
}
@keyframes auth-float {
  0%, 100% { transform: translate(0, 0) scale(1); }
  33% { transform: translate(2%, 3%) scale(1.04); }
  66% { transform: translate(-2%, -2%) scale(0.96); }
}

.auth-hero {
  text-align: center;
  padding: 0 0 1.25rem 0;
  max-width: 520px;
  margin: 0 auto;
}
.auth-eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  font-family: "Outfit", ui-sans-serif, system-ui, sans-serif;
  font-size: 0.72rem;
  font-weight: 600;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  color: #64748b;
  margin: 0 0 1rem 0;
}
.auth-eyebrow-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: linear-gradient(135deg, #22d3ee, #a78bfa);
  box-shadow: 0 0 12px rgba(56, 189, 248, 0.6);
  animation: auth-pulse-dot 2.4s ease-in-out infinite;
}
@keyframes auth-pulse-dot {
  0%, 100% { opacity: 1; transform: scale(1); }
  50% { opacity: 0.7; transform: scale(1.15); }
}
.auth-headline {
  font-family: "Outfit", ui-sans-serif, system-ui, sans-serif;
  font-size: clamp(1.6rem, 4.5vw, 2.15rem);
  font-weight: 700;
  line-height: 1.15;
  letter-spacing: -0.04em;
  margin: 0 0 0.6rem 0;
  color: #f8fafc;
}
.auth-gradient-tagline {
  font-family: "Outfit", sans-serif;
  font-size: 1rem;
  font-weight: 500;
  margin: 0 0 0.85rem 0;
  background: linear-gradient(105deg, #7dd3fc 0%, #c4b5fd 45%, #5eead4 100%);
  background-size: 200% auto;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  animation: auth-shimmer 8s ease infinite;
}
@keyframes auth-shimmer {
  0%, 100% { background-position: 0% center; }
  50% { background-position: 100% center; }
}
.auth-lead {
  font-family: "Outfit", sans-serif;
  font-size: 0.92rem;
  line-height: 1.6;
  color: #94a3b8;
  margin: 0 0 1.1rem 0;
}
.auth-lead strong { color: #e2e8f0; font-weight: 600; }
.auth-pills {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem;
  justify-content: center;
}
.auth-pill {
  font-family: "Outfit", sans-serif;
  font-size: 0.68rem;
  font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  padding: 0.35rem 0.7rem;
  border-radius: 999px;
  border: 1px solid rgba(148, 163, 184, 0.2);
  background: rgba(15, 23, 42, 0.5);
  color: #cbd5e1;
  backdrop-filter: blur(8px);
}

.auth-form-label {
  font-family: "Outfit", sans-serif;
  font-size: 0.68rem;
  font-weight: 700;
  letter-spacing: 0.22em;
  text-transform: uppercase;
  color: #64748b;
  margin: 0 0 0.55rem 0;
  text-align: center;
}
.auth-field-hint {
  font-family: "Outfit", sans-serif;
  font-size: 0.72rem;
  font-weight: 600;
  color: #94a3b8;
  margin: 0.35rem 0 0.2rem 0;
}

/* Auth mode: pill bar — Streamlit horizontal radio uses stHorizontalBlock (newer) or radiogroup (older) */
[data-testid="stRadio"] {
  width: 100%;
  margin-bottom: 0.5rem !important;
}
[data-testid="stRadio"] > label {
  display: none !important;
}

/* Newer Streamlit: options in columns inside stRadio */
[data-testid="stRadio"] [data-testid="stHorizontalBlock"] {
  display: flex !important;
  flex-wrap: nowrap !important;
  width: 100% !important;
  padding: 5px !important;
  margin: 0 !important;
  box-sizing: border-box !important;
  gap: 4px !important;
  background: rgba(7, 10, 18, 0.92) !important;
  border-radius: 999px !important;
  border: 1px solid rgba(148, 163, 184, 0.2) !important;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.05);
}
[data-testid="stRadio"] [data-testid="stHorizontalBlock"] > div[data-testid="column"] {
  flex: 1 1 0 !important;
  min-width: 0 !important;
}
[data-testid="stRadio"] [data-testid="stHorizontalBlock"] [data-testid="column"] label {
  width: 100% !important;
  min-height: 44px !important;
  margin: 0 !important;
  padding: 0.55rem 0.65rem !important;
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
  border-radius: 999px !important;
  cursor: pointer !important;
  font-family: "Outfit", sans-serif !important;
  font-weight: 700 !important;
  font-size: 0.88rem !important;
  color: #94a3b8 !important;
  background: transparent !important;
  border: 2px solid transparent !important;
  transition: color 0.15s ease, background 0.2s ease, box-shadow 0.2s ease !important;
}
[data-testid="stRadio"] [data-testid="stHorizontalBlock"] [data-testid="column"] label:has(input:checked) {
  color: #f8fafc !important;
  background: linear-gradient(135deg, #0369a1 0%, #0ea5e9 48%, #22d3ee 100%) !important;
  box-shadow: 0 4px 20px rgba(14, 165, 233, 0.42) !important;
}
[data-testid="stRadio"] [data-testid="stHorizontalBlock"] [data-testid="column"] label:has(input:checked) p,
[data-testid="stRadio"] [data-testid="stHorizontalBlock"] [data-testid="column"] label:has(input:checked) span {
  color: #f8fafc !important;
}

/* Older layout: native radiogroup */
[data-testid="stRadio"] div[role="radiogroup"] {
  display: flex !important;
  flex-direction: row !important;
  align-items: stretch !important;
  gap: 4px !important;
  width: 100% !important;
  padding: 5px !important;
  margin: 0 !important;
  box-sizing: border-box !important;
  background: rgba(7, 10, 18, 0.92) !important;
  border-radius: 999px !important;
  border: 1px solid rgba(148, 163, 184, 0.2) !important;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.05);
}
[data-testid="stRadio"] div[role="radiogroup"] > label {
  flex: 1 1 0 !important;
  min-width: 0 !important;
  margin: 0 !important;
  padding: 0.55rem 0.65rem !important;
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
  border-radius: 999px !important;
  cursor: pointer !important;
  font-family: "Outfit", sans-serif !important;
  font-weight: 700 !important;
  font-size: 0.88rem !important;
  color: #94a3b8 !important;
  background: transparent !important;
  border: 2px solid transparent !important;
}
[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) {
  color: #f8fafc !important;
  background: linear-gradient(135deg, #0369a1 0%, #0ea5e9 48%, #22d3ee 100%) !important;
  box-shadow: 0 4px 20px rgba(14, 165, 233, 0.42) !important;
}

/* Glass form panel */
.main .block-container form {
  margin-top: 0.15rem;
  padding: 1rem 1.15rem 1.2rem;
  border-radius: 18px;
  border: 1px solid rgba(148, 163, 184, 0.15);
  background: linear-gradient(165deg, rgba(30, 41, 59, 0.55) 0%, rgba(15, 23, 42, 0.88) 100%);
  box-shadow:
    0 28px 56px rgba(0, 0, 0, 0.42),
    inset 0 1px 0 rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(18px);
  -webkit-backdrop-filter: blur(18px);
}

[data-testid="stTextInput"] input {
  font-family: "IBM Plex Mono", ui-monospace, monospace !important;
  border-radius: 12px !important;
  border: 1px solid rgba(148, 163, 184, 0.15) !important;
  background: rgba(7, 10, 18, 0.55) !important;
  color: #e2e8f0 !important;
  padding: 0.65rem 0.85rem !important;
  transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
}
[data-testid="stTextInput"] input:focus {
  border-color: rgba(56, 189, 248, 0.55) !important;
  box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.12) !important;
}
[data-testid="stTextInput"] input::placeholder {
  color: #64748b !important;
}

.main .block-container form .stButton > button[kind="primary"] {
  font-family: "Outfit", sans-serif !important;
  font-weight: 700 !important;
  border-radius: 12px !important;
  padding: 0.65rem 1rem !important;
  margin-top: 0.45rem;
  background: linear-gradient(135deg, #0284c7 0%, #0ea5e9 40%, #22d3ee 100%) !important;
  box-shadow: 0 8px 26px rgba(14, 165, 233, 0.38) !important;
}

.auth-alert {
  font-family: "Outfit", sans-serif;
  font-size: 0.88rem;
  padding: 0.65rem 0.85rem;
  border-radius: 12px;
  margin-top: 0.5rem;
}
.auth-alert-error {
  background: rgba(239, 68, 68, 0.12);
  border: 1px solid rgba(248, 113, 113, 0.35);
  color: #fecaca;
}

.auth-demo-hint {
  display: flex;
  align-items: flex-start;
  gap: 0.65rem;
  max-width: 520px;
  margin: 1.25rem auto 0;
  padding: 0.8rem 1rem;
  border-radius: 14px;
  border: 1px solid rgba(148, 163, 184, 0.12);
  background: rgba(15, 23, 42, 0.5);
  font-family: "Outfit", sans-serif;
  font-size: 0.82rem;
  line-height: 1.5;
  color: #94a3b8;
}
.auth-demo-hint code {
  font-family: "IBM Plex Mono", monospace;
  font-size: 0.8rem;
  color: #7dd3fc;
  background: rgba(56, 189, 248, 0.1);
  padding: 0.1rem 0.35rem;
  border-radius: 6px;
}
.auth-demo-icon {
  flex-shrink: 0;
  width: 1.45rem;
  height: 1.45rem;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 8px;
  background: rgba(56, 189, 248, 0.12);
  color: #38bdf8;
  font-size: 0.85rem;
}

@media (prefers-reduced-motion: reduce) {
  .auth-orb, .auth-gradient-tagline, .auth-eyebrow-dot {
    animation: none !important;
  }
  .auth-o1, .auth-o2, .auth-o3 { opacity: 0.35; }
}
</style>
"""
