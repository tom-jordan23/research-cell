###############################################################################
#  RESEARCH CELL - OPERATIONS COMMAND CENTER
#  "In knowledge, there is power."
###############################################################################

.PHONY: help install dev build test lint clean docker-build docker-up docker-down docker-logs k8s-deploy k8s-delete helm-install helm-upgrade helm-uninstall

# Default target
.DEFAULT_GOAL := help

# Colors for output
CYAN := \033[36m
GREEN := \033[32m
YELLOW := \033[33m
RED := \033[31m
RESET := \033[0m

###############################################################################
# HELP
###############################################################################

help: ## Display this help message
	@echo ""
	@echo "$(CYAN)╔═══════════════════════════════════════════════════════════════════╗$(RESET)"
	@echo "$(CYAN)║  RESEARCH CELL - OPERATIONS COMMAND CENTER                        ║$(RESET)"
	@echo "$(CYAN)╚═══════════════════════════════════════════════════════════════════╝$(RESET)"
	@echo ""
	@echo "$(GREEN)Available commands:$(RESET)"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(CYAN)%-20s$(RESET) %s\n", $$1, $$2}'
	@echo ""

###############################################################################
# LOCAL DEVELOPMENT
###############################################################################

install: ## Install all dependencies
	@echo "$(GREEN)► Installing backend dependencies...$(RESET)"
	cd backend && pip install -e ".[dev]"
	@echo "$(GREEN)► Installing frontend dependencies...$(RESET)"
	cd frontend && npm install
	@echo "$(GREEN)✓ Dependencies installed$(RESET)"

dev: ## Start development servers (backend + frontend)
	@echo "$(GREEN)► Starting Research Cell in development mode...$(RESET)"
	@echo "$(YELLOW)  Backend: http://localhost:8000$(RESET)"
	@echo "$(YELLOW)  Frontend: http://localhost:3000$(RESET)"
	@echo "$(YELLOW)  API Docs: http://localhost:8000/docs$(RESET)"
	@trap 'kill 0' SIGINT; \
	cd backend && uvicorn main:app --reload --port 8000 & \
	cd frontend && npm run dev & \
	wait

dev-backend: ## Start backend only
	@echo "$(GREEN)► Starting Command Center...$(RESET)"
	cd backend && uvicorn main:app --reload --port 8000

dev-frontend: ## Start frontend only
	@echo "$(GREEN)► Starting Secure Terminal...$(RESET)"
	cd frontend && npm run dev

###############################################################################
# BUILD
###############################################################################

build: ## Build for production
	@echo "$(GREEN)► Building Research Cell...$(RESET)"
	cd frontend && npm run build
	@echo "$(GREEN)✓ Build complete$(RESET)"

###############################################################################
# TESTING
###############################################################################

test: ## Run all tests
	@echo "$(GREEN)► Running tests...$(RESET)"
	cd backend && pytest -v
	cd frontend && npm run test 2>/dev/null || echo "$(YELLOW)Frontend tests not configured yet$(RESET)"

test-backend: ## Run backend tests only
	@echo "$(GREEN)► Running backend tests...$(RESET)"
	cd backend && pytest -v

lint: ## Run linters
	@echo "$(GREEN)► Running linters...$(RESET)"
	cd backend && ruff check . && mypy .
	cd frontend && npm run lint

###############################################################################
# DOCKER OPERATIONS
###############################################################################

docker-build: ## Build Docker images
	@echo "$(GREEN)► Building Docker images...$(RESET)"
	docker-compose build
	@echo "$(GREEN)✓ Images built$(RESET)"

docker-up: ## Start Docker containers
	@echo "$(GREEN)► Starting Research Cell containers...$(RESET)"
	docker-compose up -d
	@echo ""
	@echo "$(GREEN)╔═══════════════════════════════════════════════════════════════════╗$(RESET)"
	@echo "$(GREEN)║  RESEARCH CELL - OPERATIONAL                                      ║$(RESET)"
	@echo "$(GREEN)╠═══════════════════════════════════════════════════════════════════╣$(RESET)"
	@echo "$(GREEN)║  Terminal: http://localhost:3000                                  ║$(RESET)"
	@echo "$(GREEN)║  API:      http://localhost:8000                                  ║$(RESET)"
	@echo "$(GREEN)║  Docs:     http://localhost:8000/docs                             ║$(RESET)"
	@echo "$(GREEN)╚═══════════════════════════════════════════════════════════════════╝$(RESET)"

docker-up-full: ## Start all containers including agent worker
	@echo "$(GREEN)► Starting Research Cell (full deployment)...$(RESET)"
	docker-compose --profile full up -d

docker-down: ## Stop Docker containers
	@echo "$(YELLOW)► Stopping Research Cell containers...$(RESET)"
	docker-compose down
	@echo "$(GREEN)✓ Containers stopped$(RESET)"

docker-logs: ## View Docker logs
	docker-compose logs -f

docker-logs-api: ## View API logs only
	docker-compose logs -f api

docker-clean: ## Remove containers, volumes, and images
	@echo "$(RED)► Cleaning up Docker resources...$(RESET)"
	docker-compose down -v --rmi local
	@echo "$(GREEN)✓ Cleanup complete$(RESET)"

###############################################################################
# KUBERNETES / RANCHER
###############################################################################

k8s-deploy: ## Deploy to Kubernetes using kustomize
	@echo "$(GREEN)► Deploying to Kubernetes...$(RESET)"
	kubectl apply -k k8s/
	@echo "$(GREEN)✓ Deployment complete$(RESET)"

k8s-delete: ## Remove from Kubernetes
	@echo "$(YELLOW)► Removing from Kubernetes...$(RESET)"
	kubectl delete -k k8s/
	@echo "$(GREEN)✓ Removal complete$(RESET)"

k8s-status: ## Check Kubernetes deployment status
	@echo "$(GREEN)► Checking deployment status...$(RESET)"
	kubectl get pods -n research-cell
	kubectl get svc -n research-cell
	kubectl get ingress -n research-cell

k8s-logs: ## View Kubernetes logs
	kubectl logs -f -l app.kubernetes.io/name=research-cell -n research-cell

###############################################################################
# HELM
###############################################################################

helm-install: ## Install via Helm chart
	@echo "$(GREEN)► Installing Research Cell via Helm...$(RESET)"
	helm install research-cell ./helm/research-cell --namespace research-cell --create-namespace
	@echo "$(GREEN)✓ Helm installation complete$(RESET)"

helm-upgrade: ## Upgrade Helm release
	@echo "$(GREEN)► Upgrading Research Cell...$(RESET)"
	helm upgrade research-cell ./helm/research-cell --namespace research-cell
	@echo "$(GREEN)✓ Helm upgrade complete$(RESET)"

helm-uninstall: ## Uninstall Helm release
	@echo "$(YELLOW)► Uninstalling Research Cell...$(RESET)"
	helm uninstall research-cell --namespace research-cell
	@echo "$(GREEN)✓ Helm uninstall complete$(RESET)"

helm-template: ## Render Helm templates (dry-run)
	@echo "$(GREEN)► Rendering Helm templates...$(RESET)"
	helm template research-cell ./helm/research-cell --namespace research-cell

###############################################################################
# DATABASE
###############################################################################

db-init: ## Initialize database
	@echo "$(GREEN)► Initializing database...$(RESET)"
	cd backend && python -c "from db.init_db import init_database; import asyncio; asyncio.run(init_database())"
	@echo "$(GREEN)✓ Database initialized$(RESET)"

db-migrate: ## Run database migrations
	@echo "$(GREEN)► Running migrations...$(RESET)"
	cd backend && alembic upgrade head

###############################################################################
# UTILITIES
###############################################################################

clean: ## Clean build artifacts
	@echo "$(YELLOW)► Cleaning build artifacts...$(RESET)"
	rm -rf backend/__pycache__ backend/**/__pycache__
	rm -rf backend/.pytest_cache backend/.mypy_cache backend/.ruff_cache
	rm -rf frontend/dist frontend/node_modules/.vite
	@echo "$(GREEN)✓ Clean complete$(RESET)"

env-check: ## Verify environment configuration
	@echo "$(GREEN)► Checking environment...$(RESET)"
	@test -f .env && echo "$(GREEN)✓ .env file exists$(RESET)" || echo "$(RED)✗ .env file missing - copy from .env.example$(RESET)"
	@test -n "$$ANTHROPIC_API_KEY" && echo "$(GREEN)✓ ANTHROPIC_API_KEY is set$(RESET)" || echo "$(YELLOW)⚠ ANTHROPIC_API_KEY not set$(RESET)"

status: ## Show system status
	@echo ""
	@echo "$(CYAN)╔═══════════════════════════════════════════════════════════════════╗$(RESET)"
	@echo "$(CYAN)║  RESEARCH CELL - SYSTEM STATUS                                    ║$(RESET)"
	@echo "$(CYAN)╚═══════════════════════════════════════════════════════════════════╝$(RESET)"
	@echo ""
	@echo "$(GREEN)Docker containers:$(RESET)"
	@docker-compose ps 2>/dev/null || echo "  No containers running"
	@echo ""
	@echo "$(GREEN)Local processes:$(RESET)"
	@pgrep -f "uvicorn main:app" > /dev/null && echo "  $(GREEN)✓$(RESET) Backend running" || echo "  $(YELLOW)○$(RESET) Backend not running"
	@pgrep -f "vite" > /dev/null && echo "  $(GREEN)✓$(RESET) Frontend running" || echo "  $(YELLOW)○$(RESET) Frontend not running"
	@echo ""
