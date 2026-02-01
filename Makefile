# Production Makefile for Super SOC Platform

.PHONY: help install dev-setup infra-up infra-down migrate test lint format security-scan build push deploy clean

# Variables
PYTHON := python3.11
PIP := pip3
DOCKER := docker
DOCKER_COMPOSE := docker-compose
KUBECTL := kubectl
HELM := helm
PROJECT_NAME := supersoc
REGISTRY := supersoc.azurecr.io
VERSION := $(shell git describe --tags --always --dirty)

# Help target
help:
	@echo "Super SOC Platform - Development Commands"
	@echo ""
	@echo "Setup:"
	@echo "  make install          - Install Python dependencies"
	@echo "  make dev-setup        - Setup development environment"
	@echo "  make generate-secrets - Generate secrets and keys"
	@echo "  make generate-certs   - Generate TLS certificates"
	@echo ""
	@echo "Infrastructure:"
	@echo "  make infra-up         - Start infrastructure (databases, queues)"
	@echo "  make infra-down       - Stop infrastructure"
	@echo "  make infra-clean      - Clean infrastructure data"
	@echo ""
	@echo "Database:"
	@echo "  make migrate          - Run database migrations"
	@echo "  make migrate-down     - Rollback last migration"
	@echo "  make migration        - Create new migration"
	@echo ""
	@echo "Development:"
	@echo "  make dev              - Start all services in development mode"
	@echo "  make dev-gateway      - Start API gateway only"
	@echo "  make dev-siem         - Start SIEM service only"
	@echo "  make dev-ai           - Start AI services only"
	@echo ""
	@echo "Testing:"
	@echo "  make test             - Run all tests"
	@echo "  make test-unit        - Run unit tests"
	@echo "  make test-integration - Run integration tests"
	@echo "  make coverage         - Generate coverage report"
	@echo ""
	@echo "Code Quality:"
	@echo "  make lint             - Run linters"
	@echo "  make format           - Format code"
	@echo "  make typecheck        - Run type checker"
	@echo "  make security-scan    - Run security scans"
	@echo ""
	@echo "Build & Deploy:"
	@echo "  make build            - Build Docker images"
	@echo "  make push             - Push images to registry"
	@echo "  make deploy           - Deploy to Kubernetes"
	@echo "  make clean            - Clean build artifacts"

# Installation
install:
	$(PIP) install --upgrade pip setuptools wheel
	$(PIP) install -r requirements.txt
	$(PIP) install -r requirements-dev.txt

dev-setup: install
	@echo "Setting up development environment..."
	@mkdir -p logs data secrets certs
	@cp .env.example .env || true
	@echo "Development environment ready!"
	@echo "Please configure .env file with your settings"

generate-secrets:
	@echo "Generating secrets..."
	@$(PYTHON) scripts/generate_secrets.py
	@echo "Secrets generated in ./secrets directory"

generate-certs:
	@echo "Generating TLS certificates..."
	@$(PYTHON) scripts/generate_certs.py
	@echo "Certificates generated in ./certs directory"

# Infrastructure
infra-up:
	$(DOCKER_COMPOSE) -f deploy/docker/docker-compose.infrastructure.yml up -d
	@echo "Waiting for services to be ready..."
	@sleep 10
	@echo "Infrastructure is up!"

infra-down:
	$(DOCKER_COMPOSE) -f deploy/docker/docker-compose.infrastructure.yml down

infra-clean:
	$(DOCKER_COMPOSE) -f deploy/docker/docker-compose.infrastructure.yml down -v
	@rm -rf data/*

# Database
migrate:
	@echo "Running database migrations..."
	@$(PYTHON) scripts/migrate.py up

migrate-down:
	@echo "Rolling back last migration..."
	@$(PYTHON) scripts/migrate.py down

migration:
	@echo "Creating new migration..."
	@read -p "Migration name: " name; \
	$(PYTHON) scripts/migrate.py create $$name

# Development
dev: infra-up
	@echo "Starting all services..."
	@$(PYTHON) scripts/dev_runner.py

dev-gateway:
	@cd services/gateway && $(PYTHON) -m uvicorn main:app --reload --port 8000

dev-siem:
	@cd services/siem && $(PYTHON) -m uvicorn main:app --reload --port 8001

dev-ai:
	@cd services/ai && $(PYTHON) -m uvicorn orchestrator.main:app --reload --port 8002

# Testing
test:
	@$(PYTHON) -m pytest tests/ -v

test-unit:
	@$(PYTHON) -m pytest tests/unit/ -v

test-integration:
	@$(PYTHON) -m pytest tests/integration/ -v --tb=short

test-e2e:
	@$(PYTHON) -m pytest tests/e2e/ -v

coverage:
	@$(PYTHON) -m pytest tests/ --cov=. --cov-report=html --cov-report=term
	@echo "Coverage report generated in htmlcov/"

# Code Quality
lint:
	@echo "Running linters..."
	@$(PYTHON) -m flake8 services/ shared/
	@$(PYTHON) -m pylint services/ shared/
	@$(PYTHON) -m black --check services/ shared/
	@$(PYTHON) -m isort --check services/ shared/

format:
	@echo "Formatting code..."
	@$(PYTHON) -m black services/ shared/ tests/
	@$(PYTHON) -m isort services/ shared/ tests/

typecheck:
	@echo "Running type checker..."
	@$(PYTHON) -m mypy services/ shared/

security-scan:
	@echo "Running security scans..."
	@$(PYTHON) -m bandit -r services/ shared/ -ll
	@$(PYTHON) -m safety check

# Build & Deploy
build:
	@echo "Building Docker images..."
	@$(DOCKER) build -t $(REGISTRY)/supersoc-gateway:$(VERSION) -f deploy/docker/Dockerfile.gateway .
	@$(DOCKER) build -t $(REGISTRY)/supersoc-siem:$(VERSION) -f deploy/docker/Dockerfile.siem .
	@$(DOCKER) build -t $(REGISTRY)/supersoc-xdr:$(VERSION) -f deploy/docker/Dockerfile.xdr .
	@$(DOCKER) build -t $(REGISTRY)/supersoc-soar:$(VERSION) -f deploy/docker/Dockerfile.soar .
	@$(DOCKER) build -t $(REGISTRY)/supersoc-ai:$(VERSION) -f deploy/docker/Dockerfile.ai .
	@$(DOCKER) build -t $(REGISTRY)/supersoc-threat-intel:$(VERSION) -f deploy/docker/Dockerfile.threat-intel .
	@echo "Images built successfully!"

push:
	@echo "Pushing images to registry..."
	@$(DOCKER) push $(REGISTRY)/supersoc-gateway:$(VERSION)
	@$(DOCKER) push $(REGISTRY)/supersoc-siem:$(VERSION)
	@$(DOCKER) push $(REGISTRY)/supersoc-xdr:$(VERSION)
	@$(DOCKER) push $(REGISTRY)/supersoc-soar:$(VERSION)
	@$(DOCKER) push $(REGISTRY)/supersoc-ai:$(VERSION)
	@$(DOCKER) push $(REGISTRY)/supersoc-threat-intel:$(VERSION)
	@echo "Images pushed successfully!"

deploy:
	@echo "Deploying to Kubernetes..."
	@$(HELM) upgrade --install $(PROJECT_NAME) ./deploy/helm/supersoc \
		--namespace security \
		--create-namespace \
		--set image.tag=$(VERSION) \
		--values ./deploy/helm/values-prod.yaml
	@echo "Deployment complete!"

# Clean
clean:
	@echo "Cleaning build artifacts..."
	@find . -type d -name "__pycache__" -exec rm -rf {} +
	@find . -type d -name "*.egg-info" -exec rm -rf {} +
	@find . -type f -name "*.pyc" -delete
	@find . -type f -name "*.pyo" -delete
	@find . -type d -name ".pytest_cache" -exec rm -rf {} +
	@find . -type d -name ".mypy_cache" -exec rm -rf {} +
	@find . -type d -name "htmlcov" -exec rm -rf {} +
	@find . -type f -name ".coverage" -delete
	@echo "Clean complete!"

# Vault
vault-init:
	@echo "Initializing Vault..."
	@$(PYTHON) scripts/vault_setup.py

# Monitoring
logs:
	@$(KUBECTL) logs -f -l app=supersoc -n security --all-containers=true

dashboard:
	@echo "Opening Grafana dashboard..."
	@$(KUBECTL) port-forward -n monitoring svc/grafana 3000:3000
