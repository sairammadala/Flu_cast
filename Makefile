.PHONY: help setup install-api install-web run-api run-web dev test clean

help:
	@echo "FluCast Development Commands"
	@echo "============================"
	@echo "make setup        - Complete setup (API + Web)"
	@echo "make install-api  - Install Python backend dependencies"
	@echo "make install-web  - Install Next.js frontend dependencies"
	@echo "make run-api      - Run FastAPI backend (port 8000)"
	@echo "make run-web      - Run Next.js frontend (port 3000)"
	@echo "make dev          - Run both API and Web concurrently"
	@echo "make test         - Run tests"
	@echo "make clean        - Clean caches and build artifacts"

setup: install-api install-web
	@echo "✓ Setup complete! Run 'make dev' to start both servers"

install-api:
	@echo "Installing Python backend dependencies..."
	python3 -m venv .venv
	.venv/bin/pip install --upgrade pip
	.venv/bin/pip install -r requirements.txt
	@echo "✓ Backend dependencies installed"

install-web:
	@echo "Installing Next.js frontend dependencies..."
	cd web && npm install
	@echo "✓ Frontend dependencies installed"

run-api:
	@echo "Starting FastAPI backend on http://localhost:8000"
	.venv/bin/uvicorn fastapi_app:app --reload --port 8000

run-web:
	@echo "Starting Next.js frontend on http://localhost:3000"
	cd web && npm run dev

dev:
	@echo "Starting both servers..."
	@echo "API: http://localhost:8000"
	@echo "Web: http://localhost:3000"
	@echo "Press Ctrl+C to stop"
	@trap 'kill 0' EXIT; \
	.venv/bin/uvicorn fastapi_app:app --reload --port 8000 & \
	cd web && npm run dev

test:
	@echo "Running backend tests..."
	.venv/bin/pytest tests/ -v || true
	@echo "Running frontend tests..."
	cd web && npm run test || true

clean:
	@echo "Cleaning caches and build artifacts..."
	rm -rf .cache/
	rm -rf __pycache__/
	rm -rf flucast/__pycache__/
	rm -rf flucast/**/__pycache__/
	rm -rf web/.next/
	rm -rf web/node_modules/.cache/
	@echo "✓ Clean complete"
