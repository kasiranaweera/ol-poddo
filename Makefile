SHELL := /bin/bash

PYTHON ?= python3
VENV_DIR := backend/.venv
VENV_BIN := $(VENV_DIR)/bin
FRONTEND_DIR := frontend

.PHONY: help setup setup-backend setup-frontend migrate migrate-status dev-backend dev-frontend test test-backend test-frontend build health clean

help:
	@echo "OL-Poddo Makefile Commands:"
	@echo "  make setup          - Create backend venv, install Python & Node dependencies"
	@echo "  make migrate        - Run Alembic migrations against MIGRATION_DATABASE_URL / DATABASE_URL"
	@echo "  make migrate-status - Show current Alembic migration revision"
	@echo "  make dev-backend    - Start FastAPI dev server on http://localhost:8000"
	@echo "  make dev-frontend   - Start Vite dev server on http://localhost:5173"
	@echo "  make test           - Run backend pytest and frontend Vitest suites"
	@echo "  make test-backend   - Run backend pytest suite"
	@echo "  make test-frontend  - Run frontend Vitest suite"
	@echo "  make build          - Build frontend production bundle"
	@echo "  make health         - Check local backend /api/health endpoint"
	@echo "  make clean          - Remove Python/pytest caches and frontend dist/"

setup: setup-backend setup-frontend

setup-backend:
	@if [ ! -d "$(VENV_DIR)" ]; then $(PYTHON) -m venv $(VENV_DIR); fi
	$(VENV_BIN)/pip install --upgrade pip
	$(VENV_BIN)/pip install -r backend/requirements-dev.txt

setup-frontend:
	cd $(FRONTEND_DIR) && npm install

migrate:
	cd backend && .venv/bin/alembic upgrade head

migrate-status:
	cd backend && .venv/bin/alembic current

dev-backend:
	$(VENV_BIN)/uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000

dev-frontend:
	cd $(FRONTEND_DIR) && npm run dev

test: test-backend test-frontend

test-backend:
	$(VENV_BIN)/pytest backend/tests -v

test-frontend:
	cd $(FRONTEND_DIR) && npm test

build:
	cd $(FRONTEND_DIR) && npm run build

health:
	curl -fsS http://localhost:8000/api/health || true

clean:
	find backend -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf .pytest_cache $(FRONTEND_DIR)/dist
