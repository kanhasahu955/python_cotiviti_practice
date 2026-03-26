#################################################
# Project
#################################################

APP_NAME=cotiviti-interview-ide

APP_MODULE=app.main:app

PYTHON=python3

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

venv:
	${UV} venv
# 	$(PYTHON) -m venv .venv
activate:
	source .venv/bin/activate   

install:
	pip install -r requirements.txt

install-uv:
	$(UV) pip install -r requirements.txt


#################################################
# Development
#################################################

dev:
	@echo "Running in DEVELOPMENT mode"
	streamlit run app/main.py


dev-no-uv:
	uvicorn $(APP_MODULE) \
	--reload \
	--host $(HOST) \
	--port $(PORT)


#################################################
# Production
#################################################

prod:
	@echo "Running in PRODUCTION mode"
	make docker-build
	make docker-up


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
	@echo "make dev           -> run development"
	@echo "make prod          -> run production"
	@echo "make run           -> auto detect ENV"
	@echo ""
	@echo "make install       -> install dependencies"
	@echo "make install-uv    -> install using uv"
	@echo ""
	@echo "make docker-build  -> build docker"
	@echo "make docker-up     -> start docker"
	@echo "make docker-down   -> stop docker"
	@echo ""