"""
Project initialization helper.
Creates directory structure and configuration files for new projects.
"""

import shutil
from pathlib import Path
from typing import Optional


def initialize_project(project_name: str, target_path: Path, is_template: bool = False):
    """
    Initialize a new Ravenswood project.

    Args:
        project_name: Name of the project
        target_path: Path where project should be created
        is_template: Whether this is a template project
    """
    # Create directory structure
    directories = [
        target_path / "config",
        target_path / "sql" / "staging",
        target_path / "sql" / "core",
        target_path / "sql" / "marts",
        target_path / "data" / "raw",
        target_path / "data" / "reports",
    ]

    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)

    # Copy config templates
    toolkit_path = Path(__file__).parent.parent.parent  # toolkit/ravenswood/cli -> toolkit
    config_template_dir = toolkit_path / "config"

    if config_template_dir.exists():
        # Copy sources.yaml.template → sources.yaml
        sources_template = config_template_dir / "sources.yaml.template"
        if sources_template.exists():
            shutil.copy(sources_template, target_path / "config" / "sources.yaml")

        # Copy quality_tests.yaml.template → quality_tests.yaml
        quality_template = config_template_dir / "quality_tests.yaml.template"
        if quality_template.exists():
            shutil.copy(quality_template, target_path / "config" / "quality_tests.yaml")

    # Create .env template
    env_content = """# Database connection
DATABASE_URL=postgresql://user:password@localhost:5432/mydb

# Data source credentials
HUBSPOT_API_KEY=
STRIPE_API_KEY=
SALESFORCE_USERNAME=
SALESFORCE_PASSWORD=

# AI agents
OPENAI_API_KEY=

# Alerts
SLACK_WEBHOOK_URL=
"""
    (target_path / ".env.template").write_text(env_content)
    (target_path / ".env").write_text(env_content)

    # Create .gitignore
    gitignore_content = """# Environment
.env
*.pyc
__pycache__/
venv/
.venv/

# Data
data/raw/*
data/reports/*
!data/raw/.gitkeep
!data/reports/.gitkeep

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db
"""
    (target_path / ".gitignore").write_text(gitignore_content)

    # Create .gitkeep files
    (target_path / "data" / "raw" / ".gitkeep").touch()
    (target_path / "data" / "reports" / ".gitkeep").touch()

    # Create Makefile
    makefile_content = f"""# {project_name} - Ravenswood ETL Pipeline

.PHONY: help run extract load transform quality clean install

help:
\t@echo "Available commands:"
\t@echo "  make run        - Run full pipeline"
\t@echo "  make extract    - Extract data from sources"
\t@echo "  make load       - Load data to database"
\t@echo "  make transform  - Run SQL transformations"
\t@echo "  make quality    - Run quality checks"
\t@echo "  make clean      - Remove temporary data"
\t@echo "  make install    - Install dependencies"

run:
\travenswood run

extract:
\travenswood extract

load:
\travenswood load

transform:
\travenswood transform

quality:
\travenswood quality --report html

clean:
\trm -rf data/raw/*
\trm -rf data/reports/*
\tfind . -type d -name __pycache__ -exec rm -rf {{}} +

install:
\tpip install ravenswood-toolkit[postgres]
"""
    (target_path / "Makefile").write_text(makefile_content)

    # Create README
    readme_content = f"""# {project_name}

Ravenswood ETL pipeline for {project_name}.

## Setup

```bash
# Install Ravenswood toolkit
pip install ravenswood-toolkit[postgres]

# Configure data sources
cp .env.template .env
# Edit .env with your credentials

# Edit config/sources.yaml to enable data sources
```

## Usage

```bash
# Run full pipeline
make run

# Or individual steps
make extract
make load
make transform
make quality
```

## Project Structure

```
{project_name}/
├── config/
│   ├── sources.yaml          # Data source configuration
│   └── quality_tests.yaml    # Quality check definitions
├── sql/
│   ├── staging/              # Raw → typed transformations
│   ├── core/                 # Core business logic
│   └── marts/                # Dashboard-ready tables
├── data/
│   ├── raw/                  # Extracted raw data
│   └── reports/              # Quality reports
├── .env                      # Environment variables (gitignored)
└── Makefile                  # Common commands
```

## Adding Data Sources

```bash
# Interactive
ravenswood add-connector

# Or edit config/sources.yaml directly
```

## AI Assistance

```bash
# Generate schema from sample data
ravenswood ai schema --from data/sample.csv --output sql/staging/table.sql

# Analyze and fix data quality issues
ravenswood ai clean --file data/customers.csv

# Generate SQL from natural language
ravenswood ai sql --prompt "monthly revenue by customer segment"
```

## Documentation

- [Ravenswood Docs](https://ravenswood.data/docs)
- [Creating Connectors](https://ravenswood.data/docs/connectors)
- [AI Agents Guide](https://ravenswood.data/docs/ai-agents)
"""
    (target_path / "README.md").write_text(readme_content)

    # Create example SQL file
    example_sql = """-- Example staging model
-- This SQL file demonstrates the staging layer pattern

CREATE TABLE IF NOT EXISTS staging.stg_example AS
SELECT
    -- Extract and type raw data
    raw_data->>'id' as id,
    raw_data->>'name' as name,
    (raw_data->>'created_at')::timestamp as created_at,

    -- Add metadata
    CURRENT_TIMESTAMP as _loaded_at,
    '{{ run_id }}' as _run_id

FROM raw.example_source;
"""
    (target_path / "sql" / "staging" / "example.sql").write_text(example_sql)
