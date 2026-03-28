# Cotiviti Interview IDE — Platform Guide (legacy title)

> **Product name:** **AutoForge**. For stakeholder-ready materials (full flow, stack, features, process, and client slides), use **[`AUTOFORGE_CLIENT_PRESENTATION.md`](AUTOFORGE_CLIENT_PRESENTATION.md)** and `docs/images/autoforge/`.

This document describes the **end-to-end architecture**, **technologies**, **who it is for**, **how it runs**, and **what problems it addresses**. Companion diagrams live in `docs/images/`.

---

## 1. What this application is

**Cotiviti Interview IDE** is a **browser-based Python practice and interview preparation workspace**. Signed-in users get a personal **code editor**, **run history**, optional **run screenshots**, **syllabus and DSA tracks**, **mock AI interviews** (voice-capable), **job discovery hooks**, and **interview verification** flows (ID capture + server-side proctoring signals).

It is designed as a **single product** with three runtime personalities:

| Mode | Command | Purpose |
|------|---------|---------|
| **Local development (full stack)** | `make dev` | Streamlit + capture API + proctor API + static voice UI |
| **Local Streamlit only** | `make dev-streamlit` | UI only (no sidecars) |
| **Production (Docker + nginx)** | `make prod` | MySQL, Streamlit, APIs, nginx reverse proxy |
| **Production (PM2, no Docker)** | `make pm2-start` | Same processes managed by PM2 on a VM |

---

## 2. Who can use it

| Audience | How they benefit |
|----------|------------------|
| **Candidates / learners** | Structured Python syllabus, DSA practice, run history, analytics, mock interviews to rehearse behavior under pressure. |
| **Bootcamps & training teams** | Authenticated workspaces per user, reproducible practice sets, optional screenshot audit trail for runs. |
| **Hiring / interview ops** | Signed verification of identity capture (HMAC-backed), optional server OpenCV proctoring over WebSocket alongside the voice UI. |
| **Engineers maintaining the stack** | Clear split: Streamlit UI, FastAPI micro-endpoints, LiveKit agent worker, Docker/PM2/nginx recipes. |

---

## 3. Problems it solves

| Problem | How the platform addresses it |
|---------|----------------------------------|
| **Fragmented prep** | One app: syllabus, problems, DSA lab, editor, history, analytics, mock interview. |
| **No accountability for “who ran what”** | Users are authenticated; executions and optional screenshots are stored per user in **MySQL** (via **SQLModel**). |
| **Voice interviews need a separate stack** | **LiveKit**-based agent (`make agent-dev`) and a **static voice client** (`voice_client/`) with configurable origins and public API URLs. |
| **Weak trust in remote interviews** | **Interview capture API** stores verification artifacts with **HMAC** on user id + timestamp; **proctor API** analyzes JPEG frames server-side (brightness, face count, motion hints). |
| **“Works on my machine” in production** | **`docker-compose.prod.yml`** + **`deploy/nginx/nginx.conf`** + **`ecosystem.config.cjs`** for repeatable runs; unified **logging** (`LOG_LEVEL`, `LOG_FORMAT=json`). |

---

## 4. Technology stack

| Layer | Technology |
|-------|------------|
| **Primary UI** | **Streamlit** 1.33+, custom CSS, **streamlit-ace** editor |
| **HTTP APIs** | **FastAPI**, **Uvicorn**, **python-multipart**, **WebSockets** |
| **Data** | **MySQL 8**, **SQLModel**, **PyMySQL** |
| **Auth / users** | App-level auth (login UI + repositories), sessions in Streamlit |
| **Code execution** | In-process Python runner + **Playwright** (optional screenshots) |
| **AI / voice** | **OpenAI**-compatible client for mock interview; **Google GenAI** / **LiveKit Agents** for voice agent path |
| **Proctoring** | **OpenCV** (Haar faces, grayscale motion/brightness) on server; **OpenCV.js** in browser for client-side hints |
| **Observability** | Central `setup_logging()` — text or **JSON** lines per process |
| **Deployment** | **Docker** / **docker compose**, **nginx**, **PM2** |

---

## 5. Logical architecture (components)

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         Browser (candidate)                              │
│  Streamlit UI :8501  │  voice_client (static) :8765 or /voice via nginx   │
└───────────┬──────────────────────────────┬──────────────────────────────┘
            │                              │
            ▼                              ▼
┌───────────────────────┐      ┌──────────────────────┐      ┌─────────────┐
│   Streamlit app       │      │  Interview capture   │      │ Proctor     │
│   app/main.py         │      │  FastAPI :8777       │      │ FastAPI     │
│   (practice, mock,   │─────▶│  POST verification   │      │ WebSocket   │
│    analytics, jobs)   │ mints│  + MySQL rows        │◀─────│ :8778       │
└───────────┬───────────┘ link │                      │ JPEG │ OpenCV      │
            │                  └──────────┬───────────┘      └─────────────┘
            │                             │
            ▼                             ▼
┌───────────────────────┐      ┌──────────────────────┐
│   MySQL               │      │  Shared volume /     │
│   users, workspaces,  │      │  captures path       │
│   executions,         │      └──────────────────────┘
│   interview_verify    │
└───────────────────────┘

Optional (separate process): LiveKit agent_worker → cloud LiveKit ↔ voice clients
```

![System architecture — browser, Streamlit, MySQL, FastAPI capture & proctor, optional LiveKit](images/01-system-architecture.png)

*Figure 1 — Logical components and main data paths (HTTP, WebSocket, signed links).*

---

## 6. Complete user flow (happy path)

1. **Land on app** → Streamlit **login** (`ui/auth_page`).
2. **Practice** → Select practice set in sidebar → edit code in **Ace** → **Run** → `ExecutionService` → optional **screenshot** → history + analytics.
3. **Learn** → **Syllabus**, **Problems**, **DSA** tabs pull from catalog / APIs as implemented.
4. **Mock interview** → `mock_interview_tab` → AI conversation; user may open **voice UI** in a new window (origin from `VOICE_CLIENT_ORIGIN`).
5. **Verification (proctored path)** → Voice page loads with **signed query params** (`vuid`, `vts`, `vsig`) → user completes ID step → **POST** to capture API → row in **`interview_verification`**.
6. **Live proctor signals** → Voice UI sends **JPEG frames** over **WebSocket** to proctor API → JSON warnings merged in UI.

![User journey from login through practice, mock interview, proctoring, and verification](images/02-user-journey-flow.png)

*Figure 2 — Typical candidate journey through the product.*

---

## 7. How the application runs

### 7.1 Development (`make dev`)

`scripts/dev-all.sh` sets `APP_ENV=development`, `LOG_LEVEL=DEBUG`, creates `logs/dev/`, then:

1. Starts **Uvicorn** — `interview_capture_api` on **8777** (logs to `logs/dev/capture-api.log`).
2. Starts **Uvicorn** — `proctor_opencv_api` on **8778** (`proctor-api.log`).
3. Starts **Python http.server** — `voice_client/` on **8765** (`voice-client.log`).
4. **Foreground:** `streamlit run app/main.py` on **8501**.

By default it **frees** listeners on those ports; use `DEV_KILL_OCCUPIED_PORTS=0 make dev` to disable.

### 7.2 LiveKit voice agent (optional)

`make agent-dev` runs `livekit_agent/agent_worker.py` — connects to **LiveKit** using `.env` (`LIVEKIT_URL`, keys). Not bundled inside `make dev`.

### 7.3 Production Docker (`make prod`)

`docker-compose.prod.yml` brings up:

- **mysql** (health-checked)
- **streamlit** (headless, internal)
- **capture-api**, **proctor-api** (published ports as configured)
- **nginx** — `/` → Streamlit, `/voice/` → static files, `/ws/proctor` → proctor service

Run with `APP_ENV=production` forced for compose substitution from the Makefile target.

### 7.4 Production PM2 (`make pm2-start`)

`ecosystem.config.cjs` runs four Node-managed processes: Streamlit, both Uvicorn apps, voice static server — logs under `logs/pm2/`. Put **nginx** in front for TLS and single hostname.

![Development vs Docker production vs PM2 deployment comparison](images/03-deployment-modes.png)

*Figure 3 — How to run the same app locally, in containers, or under PM2.*

---

## 8. Security and configuration highlights

- **INTERVIEW_CAPTURE_SECRET** must match between Streamlit (link signing) and capture API (verification).
- **Public URLs** (`INTERVIEW_CAPTURE_API_PUBLIC_URL`, `PROCTOR_OPENCV_WS_PUBLIC_URL`, `VOICE_CLIENT_ORIGIN`) must reflect what the **browser** can reach (critical behind nginx or Docker).
- **CORS** on FastAPI apps is permissive for dev; tighten for production if exposing beyond a trusted UI origin.
- Never commit **`.env`**; use **`.env.example`** as the template.

---

## 9. Image index (generated diagrams)

| File | Description |
|------|-------------|
| `docs/images/01-system-architecture.png` | Browser, Streamlit, MySQL, capture API, proctor WebSocket, optional LiveKit — labeled boxes and arrows. |
| `docs/images/02-user-journey-flow.png` | Step-by-step journey: login → practice → mock interview → voice + proctor → verification POST. |
| `docs/images/03-deployment-modes.png` | Three columns: `make dev`, `make prod` (Docker + nginx), `make pm2-start` + nginx. |

Open this file from the repo in an editor or viewer that renders Markdown to see the figures inline.

---

## 10. Quick reference commands

| Goal | Command |
|------|---------|
| Full local stack | `make dev` |
| Free dev ports only | `make dev-kill-ports` |
| Prod stack | `make prod` |
| Stop prod stack | `make prod-down` |
| PM2 | `make pm2-start` / `make pm2-stop` |
| Help | `make help` |

---

*This guide reflects the repository layout as of the last update. For file-level behavior, see inline docstrings in `app/` and `livekit_agent/`.*
