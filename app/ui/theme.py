"""Modern IDE-style Streamlit theme."""

CUSTOM_CSS = """
<style>
:root {
  --bg0: #070a12;
  --bg1: #0c1020;
  --surface: rgba(22, 30, 50, 0.72);
  --border: rgba(148, 163, 184, 0.12);
  --accent: #38bdf8;
  --accent2: #a78bfa;
  --text: #f1f5f9;
  --muted: #94a3b8;
}

html, body, [class*="css"] {
  font-family: "Inter", ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif !important;
}

.block-container {
  padding-top: 0.75rem !important;
  padding-bottom: 2.5rem !important;
  max-width: 1680px !important;
}

[data-testid="stAppViewContainer"] {
  background:
    radial-gradient(ellipse 90% 60% at 100% -10%, rgba(56, 189, 248, 0.15), transparent 55%),
    radial-gradient(ellipse 70% 50% at 0% 100%, rgba(167, 139, 250, 0.1), transparent 50%),
    linear-gradient(165deg, var(--bg0) 0%, #0a0e18 45%, var(--bg1) 100%) !important;
}

/* Streamlit top chrome — keep minimal; main nav is below */
[data-testid="stHeader"] {
  background: transparent !important;
  border-bottom: none !important;
}
[data-testid="stDecoration"] {
  display: none !important;
}

/* In-app top navigation (below Streamlit header) */
.top-nav {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.65rem 0.25rem 1rem 0.25rem;
  margin-bottom: 0.25rem;
  border-bottom: 1px solid rgba(148, 163, 184, 0.12);
  animation: nav-fade-in 0.55s cubic-bezier(0.22, 1, 0.36, 1) both;
}
.top-nav-brand { display: flex; align-items: center; gap: 0.5rem; }
.top-nav-logo {
  color: #38bdf8;
  font-size: 1.25rem;
  animation: logo-glow 5s ease-in-out infinite;
}
.top-nav-title { font-weight: 750; font-size: 1.05rem; color: #f1f5f9; letter-spacing: -0.02em; }
.top-nav-user { font-size: 0.8rem; color: #94a3b8; }

.path-banner {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem 0.75rem;
  padding: 0.65rem 1rem;
  margin: 0 0 1rem 0;
  border-radius: 12px;
  border: 1px solid rgba(56, 189, 248, 0.25);
  background: rgba(15, 23, 42, 0.85);
}
.path-banner-muted {
  border-color: rgba(148, 163, 184, 0.15);
  color: #94a3b8;
  font-size: 0.9rem;
}
.path-badge {
  font-size: 0.65rem;
  font-weight: 700;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: #38bdf8;
  border: 1px solid rgba(56, 189, 248, 0.35);
  border-radius: 999px;
  padding: 0.2rem 0.55rem;
}
.path-track { color: #e2e8f0; font-weight: 600; }
.path-sep { color: #64748b; }
.path-code {
  font-family: ui-monospace, Menlo, Monaco, monospace !important;
  font-size: 0.85rem !important;
  color: #a5f3fc !important;
  background: rgba(7, 10, 18, 0.65) !important;
  padding: 0.2rem 0.45rem;
  border-radius: 6px;
}

footer { visibility: hidden; height: 0; }

/* Hero */
.hero-wrap {
  margin-bottom: 1.25rem;
  padding: 1.35rem 1.5rem;
  border-radius: 16px;
  background: linear-gradient(135deg, rgba(30, 41, 59, 0.65) 0%, rgba(15, 23, 42, 0.85) 100%);
  border: 1px solid var(--border);
  box-shadow: 0 24px 48px rgba(0, 0, 0, 0.35);
  animation: card-rise 0.6s cubic-bezier(0.22, 1, 0.36, 1) both;
}
.hero-title {
  font-size: 1.65rem;
  font-weight: 750;
  letter-spacing: -0.04em;
  margin: 0 0 0.35rem 0;
  background: linear-gradient(90deg, #f8fafc 0%, #94a3b8 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}
.hero-sub {
  color: var(--muted);
  font-size: 0.95rem;
  line-height: 1.55;
  margin: 0;
}
.badge-row { margin-top: 0.75rem; display: flex; flex-wrap: wrap; gap: 0.5rem; }
.badge {
  display: inline-block;
  font-size: 0.72rem;
  text-transform: uppercase;
  letter-spacing: 0.1em;
  padding: 0.35rem 0.65rem;
  border-radius: 999px;
  border: 1px solid rgba(56, 189, 248, 0.35);
  color: #7dd3fc;
  background: rgba(56, 189, 248, 0.08);
}

/* Form strip */
.form-strip {
  display: grid;
  grid-template-columns: 2fr 1fr 1fr;
  gap: 0.75rem;
  margin-bottom: 1rem;
  align-items: end;
}
@media (max-width: 900px) {
  .form-strip { grid-template-columns: 1fr; }
}

.panel-head {
  margin-bottom: 0.5rem;
  padding: 0.35rem 0;
}
.panel-head-txt {
  font-size: 0.7rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.16em;
  color: #64748b;
}

.field-hint {
  font-size: 0.68rem;
  text-transform: uppercase;
  letter-spacing: 0.12em;
  color: #64748b;
  margin: 0.75rem 0 0.35rem 0;
  font-weight: 600;
}

.toolbar-row {
  display: flex;
  flex-wrap: wrap;
  gap: 0.6rem;
  align-items: center;
  margin-bottom: 1rem;
}

.console-card {
  background: rgba(13, 17, 28, 0.95) !important;
  border-radius: 12px;
  padding: 1rem !important;
  border: 1px solid rgba(255, 255, 255, 0.06);
  min-height: 440px;
  max-height: 620px;
  overflow: auto;
  font-family: ui-monospace, "SF Mono", Menlo, Monaco, monospace;
  font-size: 0.8rem;
  line-height: 1.55;
}

/* Scrollable run log — full log always visible */
.console-scroll {
  background: rgba(13, 17, 28, 0.98);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 12px;
  padding: 0.85rem 1rem;
  min-height: 320px;
  max-height: min(70vh, 720px);
  overflow: auto;
  margin-top: 0.35rem;
}
.console-pre {
  margin: 0;
  font-family: ui-monospace, "SF Mono", Menlo, Monaco, monospace !important;
  font-size: 0.78rem !important;
  line-height: 1.5 !important;
  color: #e6edf3 !important;
  white-space: pre-wrap;
  word-break: break-word;
}

.metric-strip {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 0.45rem;
  margin-bottom: 0.75rem;
}
.metric-pill {
  background: rgba(15, 23, 42, 0.9);
  border: 1px solid rgba(255, 255, 255, 0.06);
  border-radius: 10px;
  padding: 0.55rem 0.4rem;
  text-align: center;
}
.metric-pill span {
  display: block;
  font-size: 0.62rem;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: #64748b;
  margin-bottom: 0.2rem;
}
.metric-pill strong {
  font-size: 1.2rem;
  font-weight: 700;
  color: #e2e8f0;
}

.stButton > button {
  transition: transform 0.18s ease, box-shadow 0.22s ease, filter 0.2s ease !important;
}
.stButton > button:hover {
  transform: translateY(-1px);
}
.stButton > button[kind="primary"] {
  background: linear-gradient(135deg, #0ea5e9 0%, #38bdf8 50%, #22d3ee 100%) !important;
  border: none !important;
  font-weight: 650 !important;
  border-radius: 10px !important;
  box-shadow: 0 4px 20px rgba(14, 165, 233, 0.35);
}
.stButton > button[kind="primary"]:hover {
  box-shadow: 0 6px 28px rgba(14, 165, 233, 0.45);
}

section[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #080c16 0%, #0a1020 100%) !important;
  border-right: 1px solid var(--border) !important;
}
section[data-testid="stSidebar"] .block-container {
  padding-top: 1.25rem !important;
}

[data-baseweb="select"] > div {
  border-radius: 10px !important;
  border-color: rgba(148, 163, 184, 0.2) !important;
}
[data-testid="stTextInput"] input, [data-testid="stTextArea"] textarea {
  border-radius: 10px !important;
}

/* Latest jobs — live pulse + detail box */
.jobs-header {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  flex-wrap: wrap;
  margin: 0.25rem 0 0.35rem 0;
}
.jobs-title {
  font-weight: 750;
  font-size: 1.05rem;
  color: #f1f5f9;
  letter-spacing: -0.02em;
}
.jobs-sub {
  font-size: 0.72rem;
  text-transform: uppercase;
  letter-spacing: 0.12em;
  color: #64748b;
  margin-left: 0.25rem;
}
.live-pulse {
  display: inline-block;
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: #22c55e;
  box-shadow: 0 0 0 0 rgba(34, 197, 94, 0.55);
  animation: jobs-pulse 1.8s ease-in-out infinite;
}
@keyframes jobs-pulse {
  0%, 100% { opacity: 1; transform: scale(1); box-shadow: 0 0 0 0 rgba(34, 197, 94, 0.45); }
  50% { opacity: 0.85; transform: scale(1.15); box-shadow: 0 0 12px 2px rgba(34, 197, 94, 0.2); }
}
.job-desc-box {
  max-height: 360px;
  overflow: auto;
  border: 1px solid rgba(148, 163, 184, 0.15);
  border-radius: 10px;
  background: rgba(7, 10, 18, 0.6);
  padding: 0.75rem 1rem;
  margin-top: 0.5rem;
}
.job-desc-pre {
  margin: 0;
  font-family: ui-monospace, Menlo, Monaco, monospace !important;
  font-size: 0.78rem !important;
  line-height: 1.45 !important;
  white-space: pre-wrap;
  word-break: break-word;
  color: #cbd5e1 !important;
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
  .stButton > button:hover {
    transform: none !important;
  }
}

@keyframes nav-fade-in {
  from { opacity: 0; transform: translateY(-8px); }
  to { opacity: 1; transform: translateY(0); }
}
@keyframes card-rise {
  from { opacity: 0; transform: translateY(14px); }
  to { opacity: 1; transform: translateY(0); }
}
@keyframes gradient-shift {
  0%, 100% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
}
@keyframes logo-glow {
  0%, 100% { filter: drop-shadow(0 0 6px rgba(56, 189, 248, 0.35)); }
  50% { filter: drop-shadow(0 0 12px rgba(167, 139, 250, 0.45)); }
}

.glass-card-anim {
  border-radius: 16px;
  border: 1px solid rgba(148, 163, 184, 0.18);
  background: linear-gradient(145deg, rgba(30, 41, 59, 0.55) 0%, rgba(15, 23, 42, 0.82) 100%);
  backdrop-filter: blur(14px);
  -webkit-backdrop-filter: blur(14px);
  padding: 1.2rem 1.45rem;
  margin-bottom: 0.75rem;
  box-shadow: 0 24px 56px rgba(0, 0, 0, 0.32);
  animation: card-rise 0.65s cubic-bezier(0.22, 1, 0.36, 1) both;
}

.analytics-hero { margin-bottom: 0; padding: 0 !important; border: none !important; background: transparent !important; box-shadow: none !important; }
.analytics-title {
  font-size: 1.55rem;
  font-weight: 750;
  margin: 0 0 0.4rem 0;
  letter-spacing: -0.03em;
  background: linear-gradient(100deg, #f8fafc 0%, #7dd3fc 40%, #a78bfa 75%, #f8fafc 100%);
  background-size: 220% auto;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  animation: gradient-shift 10s ease infinite;
}
.analytics-sub { color: #94a3b8; margin: 0; font-size: 0.92rem; line-height: 1.5; }
</style>
"""
