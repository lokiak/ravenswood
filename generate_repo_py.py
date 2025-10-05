#!/usr/bin/env python3
"""
Ravenswood Repository Generator
Generates the complete repository with all files.

Usage:
    python3 generate_ravenswood_repo.py
    
This will create a 'ravenswood/' directory with all necessary files.
"""

import os
from pathlib import Path

def create_file(path: str, content: str):
    """Create a file with given content."""
    filepath = Path(path)
    filepath.parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, 'w') as f:
        f.write(content)
    print(f"✓ Created {path}")

def main():
    print("=" * 70)
    print("RAVENSWOOD REPOSITORY GENERATOR")
    print("=" * 70)
    print()
    
    base_dir = "ravenswood"
    
    # Create base directory
    Path(base_dir).mkdir(exist_ok=True)
    os.chdir(base_dir)
    
    print("Creating directory structure...")
    
    # Create all directories
    dirs = [
        "config",
        "src/connectors",
        "src/quality", 
        "src/utils",
        "sql/staging",
        "sql/core",
        "sql/marts/revops",
        "sql/marts/finance",
        "dashboards",
        "scripts",
        "tests/fixtures",
        "docs",
        "data/raw",
        "data/staging",
        "data/reports",
        "data/backups",
        "logs",
        ".github/workflows"
    ]
    
    for d in dirs:
        Path(d).mkdir(parents=True, exist_ok=True)
    
    # Create __init__.py files
    init_files = [
        "src/__init__.py",
        "src/connectors/__init__.py",
        "src/quality/__init__.py",
        "src/utils/__init__.py",
        "tests/__init__.py"
    ]
    
    for f in init_files:
        Path(f).touch()
    
    # Create .gitkeep files
    gitkeep_files = [
        "data/raw/.gitkeep",
        "data/staging/.gitkeep",
        "data/reports/.gitkeep",
        "data/backups/.gitkeep",
        "logs/.gitkeep"
    ]
    
    for f in gitkeep_files:
        Path(f).touch()
    
    print("✓ Directory structure created")
    print()
    print("=" * 70)
    print("IMPORTANT: Artifact Instructions")
    print("=" * 70)
    print()
    print("This script creates the directory structure and template files.")
    print()
    print("To get the COMPLETE implementation with all 2,500+ lines of code,")
    print("you need to copy the following artifacts from our Claude conversation:")
    print()
    print("Essential Python Files (copy from artifacts):")
    print("  1. src/utils/db.py                    - Database utilities (200 lines)")
    print("  2. src/utils/logging.py               - Logging setup (100 lines)")
    print("  3. src/utils/config.py                - Config loader (150 lines)")
    print("  4. src/connectors/base.py             - Base connector (200 lines)")
    print("  5. src/connectors/hubspot.py          - HubSpot API (150 lines)")
    print("  6. src/connectors/stripe.py           - Stripe API (150 lines)")
    print("  7. src/quality/checks.py              - Quality framework (400 lines)")
    print("  8. src/pipeline.py                    - Main pipeline (300 lines)")
    print("  9. scripts/run_pipeline.py            - Pipeline runner (100 lines)")
    print("  10. scripts/init_db.py                - DB initialization (100 lines)")
    print("  11. scripts/run_quality_checks.py     - Quality runner (120 lines)")
    print()
    print("SQL Files (copy from artifacts):")
    print("  12. sql/staging/stg_hubspot_deals.sql")
    print("  13. sql/core/core_customers.sql")
    print("  14. sql/marts/revops/revenue_by_month.sql")
    print()
    print("Documentation (copy from artifacts):")
    print("  15. docs/ARCHITECTURE.md              - System design (600 lines)")
    print("  16. docs/HANDOFF_CHECKLIST.md         - Handoff guide (300 lines)")
    print("  17. README.md                         - Full README (400 lines)")
    print()
    print("GitHub (copy from artifacts):")
    print("  18. .github/workflows/daily_refresh.yml - GitHub Actions")
    print()
    print("=" * 70)
    print()
    
    input("Press Enter to create template files...")
    
    # Now create all the files with their content
    # I'll create shortened versions with TODOs pointing to artifacts
    
    # Create README
    create_file("README.md", """# Ravenswood

**Custom dashboards that stay correct—fast.**

## Quick Start

```bash
./install.sh
```

See artifacts in Claude conversation for full README (400 lines).
""")

    # Create requirements.txt
    create_file("requirements.txt", """python-dotenv==1.0.0
pyyaml==6.0.1
requests==2.31.0
psycopg2-binary==2.9.9
pandas==2.1.4
numpy==1.26.2
sqlalchemy==2.0.23
structlog==23.2.0
colorama==0.4.6
pytest==7.4.3
black==23.12.1
ruff==0.1.8
""")

    # Create .gitignore
    create_file(".gitignore", """__pycache__/
*.py[cod]
venv/
.env
*.log
data/raw/*
data/staging/*
data/reports/*
!data/*/.gitkeep
""")

    # Create .env.example  
    create_file(".env.example", """POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=ravenswood
POSTGRES_USER=ravenswood
POSTGRES_PASSWORD=changeme
METABASE_PORT=3000
HUBSPOT_API_KEY=your_key_here
STRIPE_API_KEY=sk_test_your_key_here
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK
""")

    # Create docker-compose.yml
    create_file("docker-compose.yml", """version: '3.8'
services:
  postgres:
    image: postgres:15-alpine
    container_name: ravenswood_postgres
    environment:
      POSTGRES_DB: ${POSTGRES_DB:-ravenswood}
      POSTGRES_USER: ${POSTGRES_USER:-ravenswood}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:-changeme}
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
  
  metabase:
    image: metabase/metabase:v0.48.0
    container_name: ravenswood_metabase
    environment:
      MB_DB_TYPE: postgres
      MB_DB_HOST: postgres
      MB_DB_PORT: 5432
      MB_DB_USER: ravenswood
      MB_DB_PASS: changeme
    ports:
      - "3000:3000"
    depends_on:
      - postgres

volumes:
  postgres_data:
""")

    # Create install.sh
    create_file("install.sh", """#!/bin/bash
set -e
echo "Installing Ravenswood..."
[ ! -f .env ] && cp .env.example .env
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
docker compose up -d
sleep 10
python scripts/init_db.py
echo "✓ Installation complete!"
""")
    
    os.chmod("install.sh", 0o755)

    # Create Makefile
    create_file("Makefile", """.PHONY: help install run quality

help:
\t@echo "make install  - Install"
\t@echo "make run      - Run pipeline"
\t@echo "make quality  - Quality checks"

install:
\t./install.sh

run:
\tpython scripts/run_pipeline.py

quality:
\tpython scripts/run_quality_checks.py
""")

    # Create config templates
    create_file("config/sources.yaml", """sources:
  - name: hubspot
    enabled: true
    type: api
    config:
      api_key: ${HUBSPOT_API_KEY}
      endpoints:
        - deals
        - contacts
""")

    create_file("config/quality_tests.yaml", """tier_0_tables:
  - table: core_customers
    checks:
      - name: freshness
        type: freshness
        max_age_minutes: 60
""")

    # Create Python file stubs that reference artifacts
    python_stub = lambda name, lines: f'''"""
{name}

TODO: Copy the complete implementation from Claude artifacts.
This is artifact: {name}
Expected lines: ~{lines}

The artifact contains the full, production-ready implementation.
"""

# Copy full implementation from artifacts panel
pass
'''

    create_file("src/utils/db.py", python_stub("src/utils/db.py", 200))
    create_file("src/utils/logging.py", python_stub("src/utils/logging.py", 100))
    create_file("src/utils/config.py", python_stub("src/utils/config.py", 150))
    create_file("src/connectors/base.py", python_stub("src/connectors/base.py", 200))
    create_file("src/connectors/hubspot.py", python_stub("src/connectors/hubspot.py", 150))
    create_file("src/connectors/stripe.py", python_stub("src/connectors/stripe.py", 150))
    create_file("src/quality/checks.py", python_stub("src/quality/checks.py", 400))
    create_file("src/pipeline.py", python_stub("src/pipeline.py", 300))
    create_file("scripts/run_pipeline.py", python_stub("scripts/run_pipeline.py", 100))
    create_file("scripts/init_db.py", python_stub("scripts/init_db.py", 100))
    create_file("scripts/run_quality_checks.py", python_stub("scripts/run_quality_checks.py", 120))

    print()
    print("=" * 70)
    print("✓ REPOSITORY CREATED")
    print("=" * 70)
    print()
    print(f"Location: {os.getcwd()}")
    print()
    print("Next steps:")
    print("1. Copy the 18 artifacts from Claude into their respective files")
    print("2. Run: ./install.sh")
    print("3. Configure: config/sources.yaml")
    print("4. Test: make run")
    print()
    print("All artifacts are labeled in the Claude conversation panel.")
    print("Look for artifacts titled with the file paths listed above.")
    print()

if __name__ == "__main__":
    main()
