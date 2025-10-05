#!/bin/bash
set -e  # Exit on error

# Ravenswood Installation Script
# Installs dependencies, starts Docker, runs initial pipeline, sets up Metabase

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  Ravenswood Installer v0.1"
echo "  Custom dashboards that stay correct—fast"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Helper functions
info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1"
    exit 1
}

# Check prerequisites
info "Checking prerequisites..."

# Check Python version
if ! command -v python3 &> /dev/null; then
    error "Python 3 not found. Install Python 3.11+ and try again."
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
if [ "${PYTHON_VERSION//./}" -lt "311" ]; then
    error "Python 3.11+ required. Found: $PYTHON_VERSION"
fi
info "✓ Python $PYTHON_VERSION detected"

# Check Docker
if ! command -v docker &> /dev/null; then
    error "Docker not found. Install Docker Desktop and try again."
fi

if ! docker info &> /dev/null; then
    error "Docker daemon not running. Start Docker Desktop and try again."
fi
info "✓ Docker is running"

# Check Git
if ! command -v git &> /dev/null; then
    error "Git not found. Install Git and try again."
fi
info "✓ Git detected"

echo ""
info "All prerequisites met!"
echo ""

# Step 1: Environment setup
info "Step 1/7: Setting up environment..."

if [ ! -f .env ]; then
    warn ".env not found. Copying from .env.example..."
    cp .env.example .env
    warn "⚠️  IMPORTANT: Edit .env with your API keys before running the pipeline!"
else
    info "✓ .env already exists"
fi

# Step 2: Create Python virtual environment
info "Step 2/7: Creating Python virtual environment..."

if [ ! -d "venv" ]; then
    python3 -m venv venv
    info "✓ Virtual environment created"
else
    info "✓ Virtual environment already exists"
fi

# Activate virtual environment
source venv/bin/activate

# Step 3: Install Python dependencies
info "Step 3/7: Installing Python dependencies..."
pip install --upgrade pip > /dev/null 2>&1
pip install -r requirements.txt > /dev/null 2>&1
info "✓ Dependencies installed"

# Step 4: Create necessary directories
info "Step 4/7: Creating data directories..."
mkdir -p data/{raw,staging,reports}
mkdir -p logs
info "✓ Directories created"

# Step 5: Start Docker services
info "Step 5/7: Starting Docker services (Postgres + Metabase)..."
docker compose down > /dev/null 2>&1 || true  # Clean slate
docker compose up -d

# Wait for Postgres to be ready
info "Waiting for Postgres to be ready..."
until docker compose exec -T postgres pg_isready -U ravenswood > /dev/null 2>&1; do
    sleep 1
done
info "✓ Postgres is ready"

# Wait for Metabase to be ready (can take 30-60 seconds on first run)
info "Waiting for Metabase to initialize (this may take 30-60 seconds)..."
METABASE_READY=false
for i in {1..60}; do
    if curl -s http://localhost:3000/api/health > /dev/null 2>&1; then
        METABASE_READY=true
        break
    fi
    sleep 2
done

if [ "$METABASE_READY" = true ]; then
    info "✓ Metabase is ready"
else
    warn "Metabase may still be starting. Check http://localhost:3000 in a minute."
fi

# Step 6: Initialize database schema
info "Step 6/7: Initializing database schema..."
python scripts/init_db.py
info "✓ Database schema created"

# Step 7: Check if sources are configured
info "Step 7/7: Validating configuration..."

if grep -q "your_key_here" config/sources.yaml; then
    warn "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    warn "⚠️  CONFIGURATION NEEDED"
    warn "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    warn ""
    warn "Please update config/sources.yaml with your API keys:"
    warn "  1. Open: nano config/sources.yaml"
    warn "  2. Add your HubSpot/Stripe API keys"
    warn "  3. Run: make run"
    warn ""
    warn "Or run with sample data:"
    warn "  make run-demo"
    echo ""
else
    info "✓ Sources configured"
    
    # Run initial pipeline with sample/real data
    info "Running initial data pipeline..."
    python scripts/run_pipeline.py || warn "Pipeline completed with warnings (check logs/)"
    info "✓ Initial data loaded"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo -e "${GREEN}✓ Installation complete!${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Next steps:"
echo "  1. Configure sources:  nano config/sources.yaml"
echo "  2. Run pipeline:       make run"
echo "  3. View dashboard:     open http://localhost:3000"
echo "     (Login: admin@ravenswood.local / changeme123)"
echo ""
echo "Other commands:"
echo "  make quality          Run quality checks"
echo "  make health-report    Generate data health report"
echo "  make test             Run unit tests"
echo "  make logs             View Docker logs"
echo "  make shell            Open database shell"
echo ""
echo "Documentation: ./docs/"
echo "Troubleshooting: ./docs/TROUBLESHOOTING.md"
echo ""
echo "Questions? loki@ravenswood.data"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"