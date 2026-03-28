# AutoForge — Client Presentation Pack

**Product:** AutoForge — unified interview preparation & technical assessment workspace  
**Audience:** Stakeholders, engineering leadership, hiring partners, implementation teams  
**Companion visuals:** `docs/images/autoforge/` (PNG slides, embed below)

---

## 1. Executive summary

**AutoForge** is a **web-based platform** that combines **Python practice**, **data structures & algorithms (DSA) labs**, **AI-powered mock interviews** (text and voice paths), **run history with optional visual proof (screenshots)**, **learning syllabus**, **job discovery integrations**, and **proctored verification** (identity capture + server-side video analytics).  

It is built for **candidates** who need one place to prepare, and for **organizations** that need **traceability**, **repeatable deployments**, and **stronger trust** in remote interview workflows.

---

## 2. Complete feature set

| Area | Features |
|------|----------|
| **Identity & workspace** | User accounts, per-user workspace files (tree explorer), save/load from database, multi-language syntax highlighting (execution: Python). |
| **Practice & execution** | In-browser editor (Ace), Run with timeout, stdin support, execution logs, optional **Playwright** screenshot per run stored in history. |
| **Learning** | **Syllabus** (structured Python curriculum), **Problem library**, **DSA lab** (catalog, Codeforces samples, custom URL catalog, practice timer). |
| **Insights** | **History** tab, **Analytics** (aggregated run / activity views). |
| **Career** | **Interview rail**: target company + timeline → suggested folder naming; **Jobs panel** (JSearch / RapidAPI when configured). |
| **Mock interview** | OpenAI-compatible **chat completions** for conversational practice; optional **LiveKit** realtime voice agent (`agent_worker`); static **voice UI** (`voice_client/`). |
| **Trust & proctoring** | **Capture API**: multipart upload of ID + image, **HMAC** signature on user id + timestamp; **Proctor API**: **WebSocket** stream of JPEG frames, **OpenCV** (Haar face detection, brightness, motion hints). |
| **Operations** | Structured **logging** (text or JSON), `make dev` / `make prod` / **PM2** / **Docker** + **nginx** recipes. |

---

## 3. Complete technology stack

| Layer | Technologies |
|-------|----------------|
| **UI** | **Streamlit** ≥1.33, custom CSS, **streamlit-ace**, **Plotly**, **Pillow** |
| **APIs** | **FastAPI**, **Uvicorn**, **python-multipart**, **websockets** |
| **Data** | **MySQL 8**, **SQLModel**, **PyMySQL** |
| **Config** | **python-dotenv**, **Pydantic**-style settings dataclass |
| **AI / voice** | **OpenAI** SDK (mock interview), **Google GenAI**, **LiveKit** API + **livekit-agents** (voice worker) |
| **Proctoring / vision** | **OpenCV** (headless), **NumPy** |
| **Automation / capture** | **Playwright** (Chromium) for run screenshots |
| **Templating / misc** | **Jinja2**, **Pygments**, **Pandas** |
| **Deployment** | **Docker** / **Docker Compose**, **nginx**, **PM2** (Node process manager for Python entrypoints) |
| **Language** | **Python 3.11** |

---

## 4. Complete architecture

### 4.1 Logical view

- **Browser** interacts primarily with **Streamlit** (main app: practice, learning, mock interview shell, settings).
- **Streamlit** reads/writes **MySQL** via **SQLModel** repositories (users, workspaces, executions, interview verification rows).
- **Voice client** (static HTML/JS) runs in a separate origin or path; opens from Streamlit with **signed query parameters** for capture API trust.
- **Interview Capture API** (FastAPI): accepts verified POSTs, persists files + metadata.
- **Proctor API** (FastAPI + WebSocket): ingests camera frames, returns JSON signals; complements browser-side **OpenCV.js** if used in the client.
- **LiveKit agent** (optional separate process): connects to **LiveKit Cloud** (or self-hosted) for realtime voice sessions.

*See Figure A2 in `docs/images/autoforge/`.*

### 4.2 Deployment view

- **Development:** one command starts APIs + static server + Streamlit (`make dev`).
- **Production (containers):** MySQL + Streamlit + both FastAPI services + **nginx** as single entry (`make prod`).
- **Production (VM):** **PM2** runs four processes; **nginx** terminates TLS and routes traffic.

*See Figure A5.*

---

## 5. Complete process (end-to-end)

### 5.1 Candidate journey

1. **Onboard** — Register / log in → session bound to `user_id`.  
2. **Orient** — Choose practice set (Python concepts, DSA, etc.) from sidebar.  
3. **Practice** — Edit code → **Run** → view output + narrative; optionally attach screenshot to history.  
4. **Learn** — Syllabus / Problems / DSA tabs for structured progress.  
5. **Simulate interview** — Mock interview tab → AI dialogue; optionally launch **voice UI** for higher fidelity.  
6. **Verification (when required)** — Open signed voice/verify link → camera + ID step → server validates HMAC → artifacts stored.  
7. **Proctoring (when enabled)** — Periodic frames to **Proctor API** → warnings surfaced in UI.  
8. **Review** — History & analytics for self-review or coach review.

### 5.2 Engineering / delivery process

1. **Configure** — Copy `.env.example` → `.env`; set DB, OpenAI keys, optional LiveKit, RapidAPI, capture secret, public URLs.  
2. **Local** — `make install-uv` (or `pip install -r requirements.txt`), `playwright-install` if screenshots needed, `make dev`.  
3. **Voice agent (optional)** — `make agent-dev` with LiveKit credentials.  
4. **QA** — Exercise capture + proctor paths behind nginx with real browser origins.  
5. **Production** — `make prod` (Docker) or `make pm2-start` + nginx; set `LOG_FORMAT=json` for log aggregation.  
6. **Operate** — `make prod-logs`, PM2 logs, MySQL backups, secret rotation.

---

## 6. Complete “stacks” (how to talk about it)

| Stack | What we mean | Typical command |
|-------|----------------|-----------------|
| **App stack** | Streamlit + FastAPI services + static voice client | `make dev` |
| **Data stack** | MySQL + SQLModel models + repositories | Docker or managed MySQL |
| **AI stack** | OpenAI-compatible API + optional LiveKit + Google GenAI for agents | `.env` keys |
| **Trust stack** | HMAC signing + capture API + OpenCV proctor WS | Shared `INTERVIEW_CAPTURE_SECRET`, TLS in prod |
| **Ops stack** | Docker Compose, nginx, PM2, structured logs | `make prod`, `ecosystem.config.cjs` |

---

## 7. Client-facing visuals (generated)

Open this file in a Markdown preview to see images inline.

### Figure A1 — Title & positioning

![AutoForge title slide](images/autoforge/01-title-slide.png)

### Figure A2 — System architecture

![AutoForge architecture](images/autoforge/02-architecture.png)

### Figure A3 — Technology stack (layers)

![AutoForge technology stack](images/autoforge/03-technology-stack.png)

### Figure A4 — Product features map

![AutoForge features](images/autoforge/04-features-map.png)

### Figure A5 — Process & deployment

![AutoForge process and deployment](images/autoforge/05-process-deployment.png)

### Figure A6 — Security & trust

![AutoForge security and trust](images/autoforge/06-security-trust.png)

*HMAC-signed links, controlled artifact storage, and server-side proctoring signals.*

### Figure A7 — Data foundation

![AutoForge data model overview](images/autoforge/07-data-model.png)

*High-level entities: users, workspaces, execution history, interview verification — backed by MySQL.*

### Figure A8 — APIs & integrations

![AutoForge APIs and integrations](images/autoforge/08-api-integrations.png)

*OpenAI-compatible mock interview, LiveKit, JSearch, Capture REST, Proctor WebSocket, Playwright.*

### Figure A9 — Who it serves (personas)

![AutoForge user personas](images/autoforge/09-user-personas.png)

*Learners, training organizations, hiring and compliance stakeholders.*

### Figure A10 — Voice & verification sequence

![AutoForge voice and verification flow](images/autoforge/10-voice-verification-flow.png)

*End-to-end flow from Streamlit link minting through optional voice, proctor frames, and verified capture.*

### Figure A11 — Business value (before / after)

![AutoForge business value](images/autoforge/11-business-value.png)

*Problem/solution framing for stakeholder conversations.*

### Figure A12 — Production topology

![AutoForge production topology](images/autoforge/12-production-topology.png)

*nginx entry, app services, and MySQL — Docker Compose path; PM2 as an alternative for processes.*

### Figure A13 — Application modules (UI map)

![AutoForge application modules](images/autoforge/13-application-modules.png)

*Major areas inside the product: practice, learning, history, analytics, mock interview, settings.*

### Figure A14 — Observability

![AutoForge observability](images/autoforge/14-observability.png)

*Per-process logging, JSON option for aggregators, Docker / PM2 log streams.*

### Figure A15 — Product roadmap (indicative)

![AutoForge quarterly roadmap](images/autoforge/15-roadmap-quarters.png)

*Example phased delivery — **customize dates and scope** with your client; not a fixed commitment.*

### Figure A16 — Engagement tiers

![AutoForge engagement tiers](images/autoforge/16-engagement-tiers.png)

*Starter / Professional / Enterprise **positioning** — no dollar amounts; align support and deployment options in workshops.*

### Figure A17 — Non-functional requirements

![AutoForge NFR overview](images/autoforge/17-nonfunctional-requirements.png)

*Availability, performance, security, scale, maintainability, privacy — conversation starter for enterprise IT.*

### Figure A18 — Risks & mitigations

![AutoForge risks and mitigations](images/autoforge/18-risks-mitigations.png)

*Lightweight risk register for steering reviews.*

### Figure A19 — Success metrics (KPIs)

![AutoForge success KPIs](images/autoforge/19-success-kpis.png)

*Adoption, quality, efficiency, trust — define baselines and targets per program.*

### Figure A20 — Go-live checklist

![AutoForge go-live checklist](images/autoforge/20-go-live-checklist.png)

*Implementation closeout and pilot sign-off.*

### Slide index (all PNGs in `docs/images/autoforge/`)

| # | File | Suggested talk track |
|---|------|----------------------|
| A1 | `01-title-slide.png` | Open: product name and positioning |
| A2 | `02-architecture.png` | How components connect |
| A3 | `03-technology-stack.png` | Engineering stack |
| A4 | `04-features-map.png` | Capability overview |
| A5 | `05-process-deployment.png` | How we build and run it |
| A6 | `06-security-trust.png` | Trust for remote interviews |
| A7 | `07-data-model.png` | Data and isolation |
| A8 | `08-api-integrations.png` | Extensibility and vendors |
| A9 | `09-user-personas.png` | Who benefits |
| A10 | `10-voice-verification-flow.png` | Deep dive on voice + verify |
| A11 | `11-business-value.png` | ROI / before-after |
| A12 | `12-production-topology.png` | Infra for IT/security review |
| A13 | `13-application-modules.png` | Walkthrough of app areas |
| A14 | `14-observability.png` | Ops and logging story |
| A15 | `15-roadmap-quarters.png` | Phased delivery (tailor to client) |
| A16 | `16-engagement-tiers.png` | Commercial / support framing |
| A17 | `17-nonfunctional-requirements.png` | NFR workshop |
| A18 | `18-risks-mitigations.png` | Risk discussion |
| A19 | `19-success-kpis.png` | Program metrics |
| A20 | `20-go-live-checklist.png` | Launch readiness |

---

## 8. Configuration highlights (for implementation SOW)

| Variable (examples) | Role |
|---------------------|------|
| `APP_NAME` | Display name (default **AutoForge** in app settings). |
| `MYSQL_*` | Database connectivity. |
| `OPENAI_*` | Mock interview backend. |
| `LIVEKIT_*` | Voice rooms + agent dispatch. |
| `INTERVIEW_CAPTURE_SECRET` | Must match between Streamlit link minting and Capture API. |
| `VOICE_CLIENT_ORIGIN`, `INTERVIEW_CAPTURE_API_PUBLIC_URL`, `PROCTOR_OPENCV_WS_PUBLIC_URL` | Must match what the **browser** can reach (critical behind nginx / TLS). |
| `LOG_LEVEL`, `LOG_FORMAT` | Observability (`json` recommended in production). |

---

## 9. Legacy technical note

An earlier internal doc (`COTIVITI_PLATFORM_GUIDE.md`) described the same codebase under a working title; **AutoForge** is the **product name** for client-facing materials. Behavior and repository layout are aligned with this document.

---

*Prepared for stakeholder review. For engineering detail, see source under `app/`, `livekit_agent/`, `deploy/nginx/`, and `docker-compose.prod.yml`.*
