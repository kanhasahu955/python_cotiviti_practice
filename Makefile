#################################################
# Project
#################################################

APP_NAME=autoforge

APP_MODULE=app.main:app

# Prefer repo-root .venv (absolute path so recipes that `cd` into subdirs still find it)
REPO_ROOT := $(abspath $(dir $(lastword $(MAKEFILE_LIST))))
ifeq ($(wildcard $(REPO_ROOT)/.venv/bin/python),$(REPO_ROOT)/.venv/bin/python)
PYTHON := $(REPO_ROOT)/.venv/bin/python
else
PYTHON := python3
endif

HOST=0.0.0.0
PORT=8000

WORKERS=4

ENV_FILE=.env

UV=uv

#################################################
# ENV Loader
#################################################

ifneq (,$(wildcard $(ENV_FILE)))
	include $(ENV_FILE)
	export
endif

#################################################
# Detect ENV
#################################################

ENV ?= $(APP_ENV)

#################################################
# Setup
#################################################

.PHONY: venv activate shell

venv:
	${UV} venv
# 	$(PYTHON) -m venv .venv

# Make cannot leave your current shell "activated" (each recipe runs in a subshell).
# This starts an interactive shell with .venv already sourced; type `exit` when done.
activate shell:
	@test -f .venv/bin/activate || { echo "No .venv — run: make venv"; exit 1; }
	@echo "Virtualenv active in this subshell ($$SHELL). Type exit when done."
	. .venv/bin/activate && exec $${SHELL:-/bin/bash}

install:
	pip install -r requirements.txt

install-uv:
	$(UV) pip install -r requirements.txt

# Required once for real browser screenshots (Chromium)
playwright-install:
	$(PYTHON) -m playwright install chromium


#################################################
# Development
#################################################

COMPOSE_PROD := docker compose -f "$(REPO_ROOT)/docker-compose.prod.yml"

# Full local stack: capture API, proctor API, voice static, Streamlit (same env/logging as app settings).
# By default frees 8501 + capture/proctor/voice ports if busy; DEV_KILL_OCCUPIED_PORTS=0 make dev to skip.
.PHONY: dev dev-streamlit dev-kill-ports
dev:
	@chmod +x "$(REPO_ROOT)/scripts/dev-all.sh" 2>/dev/null || true
	@echo "Running full stack in DEVELOPMENT mode (APP_ENV=development — see scripts/dev-all.sh)"
	@"$(REPO_ROOT)/scripts/dev-all.sh"

# Streamlit only (no capture / proctor / voice servers).
dev-streamlit:
	@echo "Streamlit only — use \`make dev\` for the full stack"
	streamlit run app/main.py

# Kill whatever is listening on the same ports \`make dev\` uses (8501, INTERVIEW_CAPTURE_PORT, etc.).
dev-kill-ports:
	@cap=$${INTERVIEW_CAPTURE_PORT:-8777}; proc=$${PROCTOR_OPENCV_PORT:-8778}; voice=$${VOICE_CLIENT_PORT:-8765}; \
	for p in 8501 $$cap $$proc $$voice; do \
	  if command -v lsof >/dev/null 2>&1; then \
	    for pid in $$(lsof -nP -iTCP:$$p -sTCP:LISTEN -t 2>/dev/null | sort -u); do \
	      echo "Killing PID $$pid on port $$p"; \
	      kill $$pid 2>/dev/null || true; \
	    done; \
	  fi; \
	done; \
	echo "dev-kill-ports: done."


dev-no-uv:
	uvicorn $(APP_MODULE) \
	--reload \
	--host $(HOST) \
	--port $(PORT)


# LiveKit Agents worker (voice, OpenAI Realtime) — separate from Streamlit; uses root .env
agent-dev:
	$(PYTHON) livekit_agent/agent_worker.py dev


VOICE_CLIENT_PORT ?= 8765

# ChatGPT-style voice UI (open from Streamlit Mock interview) — http://localhost:$(VOICE_CLIENT_PORT)
# Serve from repo root with --directory so PYTHON (venv) path is not broken by `cd voice_client`.
.PHONY: voice-client voice-agent
voice-client voice-agent:
	@echo "Gemini voice UI: http://localhost:$(VOICE_CLIENT_PORT)/index.html  (also / — Ctrl+C to stop)"
	$(PYTHON) -m http.server $(VOICE_CLIENT_PORT) --directory "$(REPO_ROOT)/voice_client"

INTERVIEW_CAPTURE_PORT ?= 8777
.PHONY: interview-capture-api
interview-capture-api:
	@echo "Interview capture API: http://127.0.0.1:$(INTERVIEW_CAPTURE_PORT)/api/health  (set INTERVIEW_CAPTURE_SECRET in .env)"
	@command -v lsof >/dev/null 2>&1 && lsof -i :$(INTERVIEW_CAPTURE_PORT) -sTCP:LISTEN -t >/dev/null 2>&1 && { \
	  echo "Port $(INTERVIEW_CAPTURE_PORT) is already in use. Stop the other server (Ctrl+C in that terminal) or use a different port:"; \
	  echo "  make interview-capture-api INTERVIEW_CAPTURE_PORT=8780"; \
	  exit 1; \
	} || true
	@$(PYTHON) -c "import multipart" 2>/dev/null || { \
	  echo "Installing python-multipart (required for multipart/form uploads)…"; \
	  $(PYTHON) -m pip install -q python-multipart 2>/dev/null \
	    || $(UV) pip install -q python-multipart --python "$(PYTHON)" \
	    || { echo "Install failed — run: $(UV) pip install python-multipart --python $(PYTHON)"; exit 1; }; \
	}
	cd "$(REPO_ROOT)/app" && $(PYTHON) -m uvicorn interview_capture_api:app --host 127.0.0.1 --port $(INTERVIEW_CAPTURE_PORT)

PROCTOR_OPENCV_PORT ?= 8778
.PHONY: proctor-opencv-api
proctor-opencv-api:
	@echo "Proctor OpenCV WS: ws://127.0.0.1:$(PROCTOR_OPENCV_PORT)/ws/proctor  ·  health: http://127.0.0.1:$(PROCTOR_OPENCV_PORT)/api/health"
	@$(PYTHON) -c "import cv2" 2>/dev/null || { \
	  echo "Installing opencv-python-headless…"; \
	  $(PYTHON) -m pip install -q opencv-python-headless numpy 2>/dev/null \
	    || $(UV) pip install -q opencv-python-headless numpy --python "$(PYTHON)" \
	    || { echo "Install failed — run: $(UV) pip install opencv-python-headless numpy --python $(PYTHON)"; exit 1; }; \
	}
	cd "$(REPO_ROOT)/app" && $(PYTHON) -m uvicorn proctor_opencv_api:app --host 127.0.0.1 --port $(PROCTOR_OPENCV_PORT)


#################################################
# Production
#################################################

.PHONY: prod prod-down prod-logs pm2-start pm2-stop pm2-restart

# Docker: MySQL + Streamlit + capture API + proctor API + nginx (see docker-compose.prod.yml).
# Force APP_ENV=production for compose variable substitution (Make may export APP_ENV=development from .env).
prod:
	@echo "Starting PRODUCTION stack (docker compose — nginx on port $${NGINX_HTTP_PORT:-8080})"
	@cd "$(REPO_ROOT)" && APP_ENV=production $(COMPOSE_PROD) up -d --build
	@echo ""
	@echo "  App (via nginx): http://localhost:$${NGINX_HTTP_PORT:-8080}/"
	@echo "  Voice UI:        http://localhost:$${NGINX_HTTP_PORT:-8080}/voice/index.html"
	@echo "  Capture API:     http://localhost:$${INTERVIEW_CAPTURE_PORT:-8777}/api/health"
	@echo "  Proctor WS:      ws://localhost:$${NGINX_HTTP_PORT:-8080}/ws/proctor  (or :$${PROCTOR_OPENCV_PORT:-8778})"
	@echo "  Logs:            make prod-logs"
	@echo ""

prod-down:
	cd "$(REPO_ROOT)" && $(COMPOSE_PROD) down

prod-logs:
	cd "$(REPO_ROOT)" && $(COMPOSE_PROD) logs -f

# Bare-metal / VM: Streamlit + APIs + voice static (install: npm i -g pm2).
pm2-start:
	@mkdir -p "$(REPO_ROOT)/logs/pm2"
	@chmod +x "$(REPO_ROOT)/scripts/dev-all.sh" 2>/dev/null || true
	cd "$(REPO_ROOT)" && pm2 start ecosystem.config.cjs

pm2-stop:
	-pm2 delete autoforge-streamlit autoforge-capture-api autoforge-proctor-api autoforge-voice-static 2>/dev/null || true

pm2-restart: pm2-stop pm2-start


prod-no-uv:
	uvicorn $(APP_MODULE) \
	--host $(HOST) \
	--port $(PORT) \
	--workers $(WORKERS)


#################################################
# Auto select based on ENV
#################################################

run:
	@if [ "$(ENV)" = "production" ]; then \
		echo "ENV=production"; \
		make prod; \
	else \
		echo "ENV=development"; \
		make dev; \
	fi


#################################################
# Docker
#################################################

docker-build:
	docker compose build


docker-up:
	docker compose up


docker-up-bg:
	docker compose up -d


docker-down:
	docker compose down


docker-restart:
	docker compose down
	docker compose up -d


docker-logs:
	docker compose logs -f


#################################################
# Database helpers
#################################################

db-up:
	docker compose up db


db-reset:
	docker compose down -v


#################################################
# Utilities
#################################################

clean:
	rm -rf __pycache__
	rm -rf .pytest_cache
	rm -rf workspace/*.py


freeze:
	pip freeze > requirements.txt


#################################################
# Quick commands
#################################################

start:
	make run


restart:
	make clean
	make run


#################################################
# Help
#################################################

help:
	@echo ""
	@echo "========= Cotiviti Python IDE ========="
	@echo ""
	@echo "make dev           -> full dev stack (frees 8501/8777/8778/8765 if busy; logs in logs/dev/)"
	@echo "make dev-kill-ports -> kill only those listeners (no stack start)"
	@echo "                     skip auto-kill: DEV_KILL_OCCUPIED_PORTS=0 make dev"
	@echo "make dev-streamlit -> Streamlit only"
	@echo "make agent-dev     -> LiveKit voice agent (see livekit_agent/README.md)"
	@echo "make voice-client  -> serve Gemini voice UI only (alias: make voice-agent)"
	@echo "make prod          -> production Docker stack (MySQL + nginx + APIs + Streamlit)"
	@echo "make prod-down     -> stop production Docker stack"
	@echo "make prod-logs     -> follow production Docker logs"
	@echo "make pm2-start     -> run stack under PM2 (no Docker; needs: npm i -g pm2)"
	@echo "make pm2-stop      -> stop PM2 apps from ecosystem.config.cjs"
	@echo "make run           -> auto detect APP_ENV (production -> prod, else dev)"
	@echo ""
	@echo "make venv          -> create .venv (uv)"
	@echo "make activate      -> open a shell with .venv (or: source .venv/bin/activate)"
	@echo "make install       -> install dependencies"
	@echo "make install-uv    -> install using uv"
	@echo ""
	@echo "make docker-build  -> build docker-compose.yml (Streamlit + MySQL dev image)"
	@echo "make docker-up     -> start docker-compose.yml"
	@echo "make docker-down   -> stop docker-compose.yml"
	@echo ""