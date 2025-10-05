# Ravenswood Makefile
# Common commands for development and operations

.PHONY: help install run quality health-report test clean logs shell metabase-reset run-demo

# Default target
help:
	@echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
	@echo "  Ravenswood - Available Commands"
	@echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
	@echo ""
	@echo "Setup & Installation:"
	@echo "  make install          Full installation (Docker + deps + init DB)"
	@echo "  make clean            Remove temp data and logs"
	@echo ""
	@echo "Pipeline Operations:"
	@echo "  make run              Run full pipeline (extract → transform → load)"
	@echo "  make run-demo         Run pipeline with demo/sample data"
	@echo "  make quality          Run all quality checks"
	@echo "  make health-report    Generate HTML data health report"
	@echo ""
	@echo "Testing & Development:"
	@echo "  make test             Run unit tests"
	@echo "  make test-cov         Run tests with coverage report"
	@echo "  make lint             Run code linters (black, ruff)"
	@echo "  make format           Auto-format code"
	@echo ""
	@echo "Docker & Database:"
	@echo "  make up               Start Docker containers"
	@echo "  make down             Stop Docker containers"
	@echo "  make restart          Restart Docker containers"
	@echo "  make logs             Tail Docker logs"
	@echo "  make shell            Open psql shell"
	@echo "  make metabase-reset   Reset Metabase to defaults"
	@echo ""
	@echo "Documentation:"
	@echo "  make docs             Open documentation in browser"
	@echo ""

# ==========================================
# Installation & Setup
# ==========================================

install:
	@echo "Running full installation..."
	./install.sh

clean:
	@echo "Cleaning temporary files..."
	rm -rf data/raw/* data/staging/* data/reports/*
	rm -rf logs/*
	rm -rf .pytest_cache
	rm -rf htmlcov
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@echo "✓ Clean complete"

# ==========================================
# Pipeline Operations
# ==========================================

run:
	@echo "Running full pipeline..."
	@source venv/bin/activate && python scripts/run_pipeline.py

run-demo:
	@echo "Running pipeline with demo data..."
	@source venv/bin/activate && DEMO_MODE=true python scripts/run_pipeline.py

quality:
	@echo "Running quality checks..."
	@source venv/bin/activate && python scripts/run_quality_checks.py

health-report:
	@echo "Generating data health report..."
	@source venv/bin/activate && python scripts/generate_health_report.py
	@echo "✓ Report saved to: data/reports/health_report_$$(date +%Y%m%d).html"

# ==========================================
# Testing
# ==========================================

test:
	@echo "Running unit tests..."
	@source venv/bin/activate && pytest tests/ -v

test-cov:
	@echo "Running tests with coverage..."
	@source venv/bin/activate && pytest tests/ --cov=src --cov-report=html --cov-report=term
	@echo "✓ Coverage report: htmlcov/index.html"

lint:
	@echo "Running linters..."
	@source venv/bin/activate && black --check src/ tests/
	@source venv/bin/activate && ruff check src/ tests/

format:
	@echo "Formatting code..."
	@source venv/bin/activate && black src/ tests/ scripts/
	@source venv/bin/activate && ruff --fix src/ tests/ scripts/
	@echo "✓ Code formatted"

# ==========================================
# Docker & Database
# ==========================================

up:
	@echo "Starting Docker containers..."
	docker compose up -d
	@echo "✓ Containers started"
	@echo "  Postgres: localhost:5432"
	@echo "  Metabase: http://localhost:3000"

down:
	@echo "Stopping Docker containers..."
	docker compose down
	@echo "✓ Containers stopped"

restart:
	@echo "Restarting Docker containers..."
	docker compose restart
	@echo "✓ Containers restarted"

logs:
	@echo "Tailing Docker logs (Ctrl+C to exit)..."
	docker compose logs -f

shell:
	@echo "Opening PostgreSQL shell..."
	@docker compose exec postgres psql -U ravenswood -d ravenswood

metabase-reset:
	@echo "Resetting Metabase (this will delete all dashboards)..."
	@read -p "Are you sure? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		docker compose down metabase; \
		docker volume rm ravenswood_metabase_data || true; \
		docker compose up -d metabase; \
		echo "✓ Metabase reset. Wait 30s, then open http://localhost:3000"; \
	fi

# ==========================================
# Database Management
# ==========================================

db-init:
	@echo "Initializing database schema..."
	@source venv/bin/activate && python scripts/init_db.py

db-migrate:
	@echo "Running database migrations..."
	@source venv/bin/activate && python scripts/migrate_db.py

db-backup:
	@echo "Backing up database..."
	@mkdir -p data/backups
	@docker compose exec -T postgres pg_dump -U ravenswood ravenswood > data/backups/backup_$$(date +%Y%m%d_%H%M%S).sql
	@echo "✓ Backup saved to: data/backups/"

db-restore:
	@echo "Restoring database from backup..."
	@echo "Available backups:"
	@ls -1 data/backups/*.sql
	@read -p "Enter backup filename: " BACKUP; \
	docker compose exec -T postgres psql -U ravenswood ravenswood < data/backups/$$BACKUP
	@echo "✓ Database restored"

# ==========================================
# Documentation
# ==========================================

docs:
	@echo "Opening documentation..."
	@open docs/ARCHITECTURE.md || xdg-open docs/ARCHITECTURE.md || echo "Open docs/ manually"

# ==========================================
# Utilities
# ==========================================

env-check:
	@echo "Checking environment configuration..."
	@source venv/bin/activate && python -c "from dotenv import load_dotenv; load_dotenv(); import os; print('✓ .env loaded'); print(f'Database: {os.getenv(\"POSTGRES_DB\")}'); print(f'HubSpot: {\"Configured\" if os.getenv(\"HUBSPOT_API_KEY\") else \"Missing\"}'); print(f'Stripe: {\"Configured\" if os.getenv(\"STRIPE_API_KEY\") else \"Missing\"}')"

status:
	@echo "System status:"
	@echo "Docker containers:"
	@docker compose ps
	@echo ""
	@echo "Last pipeline run:"
	@ls -lt data/reports/ | head -n 3 || echo "No reports yet"
	@echo ""
	@echo "Database size:"
	@docker compose exec -T postgres psql -U ravenswood -d ravenswood -c "SELECT pg_size_pretty(pg_database_size('ravenswood'));" -t

quick-demo:
	@echo "Running quick demo (sample data only)..."
	@source venv/bin/activate && DEMO_MODE=true python scripts/run_pipeline.py
	@echo ""
	@echo "✓ Demo complete!"
	@echo "Open Metabase: http://localhost:3000"
	@echo "Login: admin@ravenswood.local / changeme123"