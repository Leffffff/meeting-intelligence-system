.PHONY: help install backend-install frontend-install dev-backend dev-frontend \
        test backend-test frontend-test lint typecheck build up down clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-18s\033[0m %s\n", $$1, $$2}'

install: backend-install frontend-install ## Install all dependencies

backend-install: ## Install backend deps via uv
	cd backend && uv sync

frontend-install: ## Install frontend deps via npm
	cd frontend && npm install

dev-backend: ## Run the backend with autoreload
	cd backend && uv run uvicorn app.main:app --reload --port 8000

dev-frontend: ## Run the Vite dev server
	cd frontend && npm run dev

test: backend-test frontend-test ## Run all tests

backend-test: ## Run backend tests
	cd backend && uv run pytest -q

frontend-test: ## Run frontend smoke tests
	cd frontend && npm run test

lint: typecheck ## Alias for typecheck

typecheck: ## mypy (backend) + tsc (frontend)
	cd backend && uv run mypy app
	cd frontend && npm run lint

build: ## Build docker images
	docker compose build

up: ## Start the full stack (requires .env)
	docker compose up --build

down: ## Stop the stack
	docker compose down

clean: ## Remove build artifacts and caches
	rm -rf frontend/dist frontend/node_modules backend/.venv backend/.pytest_cache backend/.mypy_cache
