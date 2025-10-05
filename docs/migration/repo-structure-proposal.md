# Ravenswood Repository Structure - Deployment Proposal

**Date:** October 4, 2025
**Goal:** Restructure for easy deployment of BI Development Kit components

---

## CURRENT PROBLEM

Current structure mixes:
- Reusable BI toolkit (connectors, pipeline, quality checks)
- Pricing system (separate business logic)
- Project-specific implementations
- Test files at root level

**User Need:** Copy/deploy toolkit to build tool-agnostic ETL pipelines with AI agent assistance

---

## PROPOSED STRUCTURE

```
ravenswood_main/
├── toolkit/                          # REUSABLE BI DEVELOPMENT KIT
│   ├── README.md                     # Toolkit documentation
│   ├── setup.py                      # Make it pip installable
│   ├── pyproject.toml
│   │
│   ├── ravenswood/                   # Core package (rename from 'src')
│   │   ├── __init__.py
│   │   ├── connectors/               # Data source connectors
│   │   │   ├── __init__.py
│   │   │   ├── base.py              # BaseConnector (already tool-agnostic)
│   │   │   ├── hubspot.py
│   │   │   ├── stripe.py
│   │   │   ├── google_sheets.py     # New
│   │   │   ├── salesforce.py        # New
│   │   │   └── csv_connector.py     # New
│   │   │
│   │   ├── pipeline/                 # Pipeline orchestration
│   │   │   ├── __init__.py
│   │   │   ├── core.py              # Main Pipeline class
│   │   │   ├── extractors.py        # Extract phase logic
│   │   │   ├── loaders.py           # Load phase logic
│   │   │   └── transformers.py      # Transform phase logic
│   │   │
│   │   ├── quality/                  # Data quality framework
│   │   │   ├── __init__.py
│   │   │   ├── checks.py
│   │   │   ├── rules.py
│   │   │   └── validators.py        # Schema validation
│   │   │
│   │   ├── cleaning/                 # Data cleaning (NEW)
│   │   │   ├── __init__.py
│   │   │   ├── rules.py             # Move from root cleaning_rules.py
│   │   │   ├── normalizers.py       # Email, phone, address normalization
│   │   │   ├── deduplication.py     # Fuzzy matching, entity resolution
│   │   │   └── outliers.py          # Outlier detection & handling
│   │   │
│   │   ├── ai_agents/                # AI AGENTS FOR ETL ASSISTANCE (NEW)
│   │   │   ├── __init__.py
│   │   │   ├── base_agent.py        # Base AI agent class
│   │   │   ├── schema_generator.py  # Generate schemas from samples
│   │   │   ├── mapping_assistant.py # Suggest field mappings
│   │   │   ├── cleaner_agent.py     # Suggest cleaning rules
│   │   │   ├── sql_generator.py     # Generate transformation SQL
│   │   │   └── anomaly_detector.py  # Detect data anomalies
│   │   │
│   │   ├── utils/                    # Utilities
│   │   │   ├── __init__.py
│   │   │   ├── config.py
│   │   │   ├── db.py                # Database abstraction (Postgres/SQLite)
│   │   │   ├── logging.py
│   │   │   └── secrets.py           # Secure credential handling
│   │   │
│   │   └── cli/                      # CLI tools (NEW)
│   │       ├── __init__.py
│   │       ├── main.py              # Main CLI entry point
│   │       ├── init_project.py      # Scaffold new project
│   │       ├── add_connector.py     # Add new data source
│   │       └── ai_assist.py         # AI agent CLI commands
│   │
│   ├── config/                       # Default configs (templates)
│   │   ├── sources.yaml.template
│   │   ├── quality_tests.yaml.template
│   │   └── pipeline.yaml.template
│   │
│   ├── scripts/                      # Utility scripts
│   │   ├── init_db.py
│   │   ├── run_pipeline.py
│   │   ├── run_quality_checks.py
│   │   └── generate_health_report.py
│   │
│   ├── sql_templates/                # SQL templates for common patterns
│   │   ├── staging/
│   │   ├── core/
│   │   └── marts/
│   │
│   ├── tests/                        # Toolkit tests
│   │   ├── test_connectors/
│   │   ├── test_pipeline/
│   │   ├── test_quality/
│   │   └── test_ai_agents/
│   │
│   └── examples/                     # Example implementations
│       ├── simple_etl/               # Minimal ETL example
│       ├── hubspot_to_postgres/
│       └── multi_source_warehouse/
│
├── pricing/                          # PRICING CALCULATOR (SEPARATE MODULE)
│   ├── README.md
│   ├── setup.py                      # Make it pip installable separately
│   ├── ... (existing structure)
│
├── projects/                         # PROJECT-SPECIFIC IMPLEMENTATIONS
│   ├── ravenswood_demo/              # Demo project (current root stuff)
│   │   ├── config/
│   │   │   ├── sources.yaml
│   │   │   └── quality_tests.yaml
│   │   ├── sql/
│   │   │   ├── staging/
│   │   │   ├── core/
│   │   │   └── marts/
│   │   ├── data/
│   │   ├── .env
│   │   └── README.md
│   │
│   └── chicago_smb/                  # Example client project
│       └── ... (similar structure)
│
├── docs/                             # Documentation
│   ├── ARCHITECTURE.md               # Existing
│   ├── DEPLOYMENT.md                 # How to deploy toolkit
│   ├── AI_AGENTS_GUIDE.md            # NEW: Using AI agents
│   ├── CREATING_CONNECTORS.md        # How to add connectors
│   └── HANDOFF_CHECKLIST.md          # Existing
│
├── .github/
│   └── workflows/
│       ├── test_toolkit.yml          # CI for toolkit
│       └── test_pricing.yml          # CI for pricing
│
├── README.md                         # Root README (points to modules)
├── Makefile                          # Root-level commands
├── docker-compose.yml                # Optional Docker setup
└── .gitignore
```

---

## KEY IMPROVEMENTS

### 1. TOOL-AGNOSTIC DESIGN

**Current:** Hardcoded to Postgres + Metabase
**Proposed:** Abstract database layer

```python
# ravenswood/utils/db.py
class DatabaseAdapter(ABC):
    """Abstract database adapter - support any SQL database"""

    @abstractmethod
    def execute(self, sql: str) -> Any:
        pass

    @abstractmethod
    def load_dataframe(self, df: pd.DataFrame, table: str) -> None:
        pass

class PostgresAdapter(DatabaseAdapter):
    """Postgres implementation"""
    pass

class SQLiteAdapter(DatabaseAdapter):
    """SQLite implementation (for local dev)"""
    pass

class SnowflakeAdapter(DatabaseAdapter):
    """Snowflake implementation"""
    pass

class BigQueryAdapter(DatabaseAdapter):
    """BigQuery implementation"""
    pass
```

**Usage:**
```python
from ravenswood.utils.db import get_adapter

# Auto-detect from config or explicit
db = get_adapter('postgres')  # or 'sqlite', 'bigquery', etc.
db.load_dataframe(df, 'staging.customers')
```

### 2. AI AGENTS FOR ETL ASSISTANCE

**New Module:** `ravenswood/ai_agents/`

#### Schema Generator Agent
```python
from ravenswood.ai_agents import SchemaGenerator

# Analyze sample data and generate schema
generator = SchemaGenerator(api_key=OPENAI_KEY)
schema = generator.analyze_sample('data/sample.csv')

# Output:
{
    'table_name': 'customers',
    'columns': [
        {'name': 'customer_id', 'type': 'VARCHAR(50)', 'nullable': False, 'primary_key': True},
        {'name': 'email', 'type': 'VARCHAR(255)', 'nullable': False},
        {'name': 'created_at', 'type': 'TIMESTAMP', 'nullable': True}
    ],
    'suggested_indexes': ['customer_id', 'email'],
    'quality_checks': [
        {'type': 'uniqueness', 'column': 'customer_id'},
        {'type': 'validity', 'column': 'email', 'regex': '...'}
    ]
}
```

#### Mapping Assistant Agent
```python
from ravenswood.ai_agents import MappingAssistant

# Suggest mappings between source and target schemas
assistant = MappingAssistant(api_key=OPENAI_KEY)
mappings = assistant.suggest_mappings(
    source_schema={'hubspot_contacts': ['firstname', 'lastname', 'email']},
    target_schema={'customers': ['full_name', 'email_address']}
)

# Output:
{
    'mappings': [
        {
            'source': ['firstname', 'lastname'],
            'target': 'full_name',
            'transform': "CONCAT(firstname, ' ', lastname)",
            'confidence': 0.95
        },
        {
            'source': 'email',
            'target': 'email_address',
            'transform': 'LOWER(TRIM(email))',
            'confidence': 0.99
        }
    ]
}
```

#### Cleaner Agent
```python
from ravenswood.ai_agents import CleanerAgent

# Analyze data quality issues and suggest fixes
cleaner = CleanerAgent(api_key=OPENAI_KEY)
issues = cleaner.analyze_table('staging.customers')

# Output:
{
    'issues_found': [
        {
            'column': 'email',
            'issue': 'invalid_format',
            'affected_rows': 847,
            'examples': ['notanemail', 'test@', '@example.com'],
            'suggested_fix': "UPDATE ... SET email = LOWER(TRIM(email)) WHERE ...",
            'auto_fixable': True
        },
        {
            'column': 'phone',
            'issue': 'inconsistent_format',
            'affected_rows': 1523,
            'examples': ['(555) 123-4567', '555-123-4567', '5551234567'],
            'suggested_fix': "UPDATE ... SET phone = REGEXP_REPLACE(phone, '[^0-9]', '', 'g')",
            'auto_fixable': True
        }
    ]
}
```

#### SQL Generator Agent
```python
from ravenswood.ai_agents import SQLGenerator

# Generate transformation SQL from natural language
generator = SQLGenerator(api_key=OPENAI_KEY)
sql = generator.generate(
    prompt="Create a marts table that shows monthly revenue by customer segment",
    available_tables=['core.customers', 'core.transactions'],
    database_type='postgres'
)

# Output:
'''
CREATE TABLE marts.monthly_revenue_by_segment AS
SELECT
    DATE_TRUNC('month', t.transaction_date) as month,
    c.segment,
    COUNT(DISTINCT c.customer_id) as customer_count,
    SUM(t.amount) as total_revenue,
    AVG(t.amount) as avg_transaction
FROM core.transactions t
JOIN core.customers c ON t.customer_id = c.customer_id
GROUP BY 1, 2
ORDER BY 1 DESC, 2;
'''
```

### 3. CLI FOR EASY DEPLOYMENT

**New CLI:** `ravenswood` command

```bash
# Install toolkit
pip install ravenswood-toolkit

# Initialize new project
ravenswood init my-bi-project
cd my-bi-project

# Add connectors interactively
ravenswood add-connector
# > Which connector? [hubspot/stripe/salesforce/custom]: hubspot
# > API key: ***
# > Endpoints [deals,contacts,companies]:
# ✓ Added HubSpot connector to config/sources.yaml

# AI-assisted schema generation
ravenswood ai schema --from data/sample.csv --output sql/staging/customers.sql
# > Analyzing sample data...
# ✓ Generated schema with 12 columns
# ✓ Added 5 quality checks
# ✓ Wrote sql/staging/stg_customers.sql

# AI-assisted mapping
ravenswood ai map --source hubspot_contacts --target core.customers
# > Analyzing schemas...
# ✓ Suggested 8 field mappings (review in sql/core/core_customers.sql)

# Run pipeline
ravenswood run
# [PHASE 1/5] EXTRACT
# ✓ Extracted 15,234 records from hubspot
# [PHASE 2/5] STAGE
# ✓ Staged 15,234 rows
# ... etc

# AI-assisted cleaning
ravenswood ai clean --table staging.customers
# > Analyzing data quality...
# Found 3 issues:
#   - email: 847 invalid formats
#   - phone: 1,523 inconsistent formats
#   - country: 234 non-ISO codes
#
# Generate fixes? [y/N]: y
# ✓ Generated sql/fixes/fix_customers_20251004.sql
# ✓ Created PR #123 with fixes
```

### 4. INSTALLABLE PACKAGES

**Make toolkit pip installable:**

```bash
# toolkit/setup.py
from setuptools import setup, find_packages

setup(
    name='ravenswood-toolkit',
    version='0.1.0',
    packages=find_packages(),
    install_requires=[
        'pandas>=2.0.0',
        'sqlalchemy>=2.0.0',
        'pyyaml>=6.0',
        'click>=8.0',
        'requests>=2.28',
        'openai>=1.0.0',  # For AI agents
    ],
    entry_points={
        'console_scripts': [
            'ravenswood=ravenswood.cli.main:cli',
        ],
    },
    extras_require={
        'postgres': ['psycopg2-binary>=2.9'],
        'bigquery': ['google-cloud-bigquery>=3.0'],
        'snowflake': ['snowflake-connector-python>=3.0'],
        'all': ['psycopg2-binary', 'google-cloud-bigquery', 'snowflake-connector-python'],
    }
)
```

**Install options:**
```bash
# Minimal install
pip install ravenswood-toolkit

# With Postgres support
pip install ravenswood-toolkit[postgres]

# With all database adapters
pip install ravenswood-toolkit[all]

# Development mode (editable)
cd toolkit && pip install -e .
```

### 5. PROJECT SCAFFOLDING

**Initialize new project:**

```bash
ravenswood init my-etl-project

# Creates:
my-etl-project/
├── config/
│   ├── sources.yaml          # Empty template
│   └── quality_tests.yaml    # Default checks
├── sql/
│   ├── staging/              # Empty, ready for SQL
│   ├── core/
│   └── marts/
├── data/
│   ├── raw/                  # Extracted data goes here
│   └── reports/              # Quality reports
├── .env.template
├── Makefile                  # Common commands
└── README.md                 # Project-specific docs
```

---

## DEPLOYMENT PATTERNS

### Pattern 1: Standalone Toolkit

**Use Case:** Deploy just the BI toolkit to build custom ETL

```bash
# Install
pip install ravenswood-toolkit[postgres]

# Create project
ravenswood init client-xyz-bi
cd client-xyz-bi

# Configure
cp .env.template .env
# Edit .env with credentials

# Add connectors
ravenswood add-connector --type salesforce --key $SF_KEY

# Run with AI assistance
ravenswood ai clean --all
ravenswood run
```

### Pattern 2: Toolkit + Pricing

**Use Case:** Consultant needs both ETL toolkit and pricing

```bash
# Install both
pip install ravenswood-toolkit ravenswood-pricing

# ETL work
ravenswood init client-project
ravenswood run

# Pricing work
cd ../ravenswood_main/pricing
python cli.py project --sources 3 --dashboards 2
```

### Pattern 3: Copy Specific Components

**Use Case:** Just need connectors or AI agents

```bash
# Copy just connectors
cp -r ravenswood_main/toolkit/ravenswood/connectors my-project/
cp -r ravenswood_main/toolkit/ravenswood/utils my-project/

# Use standalone
from connectors.hubspot import HubSpotConnector
```

### Pattern 4: Fork and Customize

**Use Case:** Client-specific customization

```bash
# Fork toolkit repo
git clone https://github.com/yourusername/ravenswood-toolkit.git
cd ravenswood-toolkit

# Create client branch
git checkout -b client-acme

# Customize
# - Add Acme-specific connectors
# - Modify cleaning rules
# - Add custom quality checks

# Deploy to client
pip install -e .
```

---

## MIGRATION STEPS

### Phase 1: Restructure (1-2 hours)

```bash
# 1. Create new structure
mkdir -p toolkit/ravenswood
mkdir -p projects/ravenswood_demo

# 2. Move core toolkit
mv src/ toolkit/ravenswood/
mv config/ toolkit/config/
mv scripts/ toolkit/scripts/

# 3. Move project-specific to demo
mv data/ projects/ravenswood_demo/
mv sql/ projects/ravenswood_demo/
cp config/*.yaml projects/ravenswood_demo/config/

# 4. Create toolkit package files
touch toolkit/setup.py
touch toolkit/README.md
touch toolkit/ravenswood/__init__.py
```

### Phase 2: Add AI Agents (2-4 hours)

```bash
# Create AI agent module
mkdir -p toolkit/ravenswood/ai_agents

# Implement base agent
# toolkit/ravenswood/ai_agents/base_agent.py

# Implement specific agents
# - schema_generator.py
# - mapping_assistant.py
# - cleaner_agent.py
# - sql_generator.py
```

### Phase 3: Create CLI (2-3 hours)

```bash
# Create CLI module
mkdir -p toolkit/ravenswood/cli

# Implement CLI commands
# - init_project.py
# - add_connector.py
# - ai_assist.py
```

### Phase 4: Database Abstraction (3-4 hours)

```bash
# Refactor db.py to support multiple backends
# toolkit/ravenswood/utils/db.py

# Implement adapters
# - PostgresAdapter
# - SQLiteAdapter
# - BigQueryAdapter (optional)
```

### Phase 5: Package and Test (2-3 hours)

```bash
# Create setup.py
# Create tests
# Test installation: pip install -e toolkit/
# Test CLI: ravenswood --help
```

---

## USAGE EXAMPLES

### Example 1: Quick ETL Pipeline

```bash
# Install
pip install ravenswood-toolkit[postgres]

# Create project
ravenswood init sales-analytics
cd sales-analytics

# Add connector
ravenswood add-connector --type salesforce

# Let AI help with schema
ravenswood ai schema --connector salesforce --object Opportunity

# Run pipeline
ravenswood run

# Check quality
ravenswood quality --report html
```

### Example 2: AI-Assisted Data Cleaning

```bash
# Connect to existing database
ravenswood connect --db postgres://localhost/mydb

# Analyze a table
ravenswood ai clean --table customers
# > Found 5 issues, generated fixes

# Apply fixes
ravenswood ai clean --table customers --apply
```

### Example 3: Custom Connector Development

```python
# my-project/connectors/custom_api.py
from ravenswood.connectors import BaseConnector

class MyAPIConnector(BaseConnector):
    def extract(self, **kwargs):
        # Your extraction logic
        data = self._make_request('GET', f'{self.config["base_url"]}/data')
        return data.json()

    def get_schema(self):
        return {
            'required': ['id', 'name'],
            'columns': {
                'id': 'VARCHAR(50)',
                'name': 'VARCHAR(255)'
            }
        }
```

---

## NEXT STEPS

1. **Review this proposal** - Does this structure meet your needs?

2. **Execute migration** - I can:
   - Restructure files automatically
   - Create setup.py for installable packages
   - Build AI agent base classes
   - Create CLI skeleton

3. **Prioritize features**:
   - Database abstraction (multi-DB support)
   - AI agents (which ones first?)
   - CLI commands (which are most valuable?)

4. **Documentation**:
   - AI Agents Guide
   - Deployment Guide
   - Connector Development Guide

---

## QUESTIONS FOR YOU

1. **Database priorities:** Which databases do you want to support first?
   - Postgres (current)
   - SQLite (for local dev)
   - BigQuery
   - Snowflake
   - Other?

2. **AI agent priorities:** Which AI agents are most valuable?
   - Schema generator
   - Mapping assistant
   - Cleaner agent
   - SQL generator
   - Anomaly detector

3. **Deployment preference:**
   - Pip installable package (recommended)
   - Copy/paste specific modules
   - Git submodules
   - Docker images

4. **Should pricing stay in same repo** or separate repo?
   - Same repo, different module (current proposal)
   - Separate repo entirely

---

**Ready to proceed?** Let me know and I can start the migration immediately.
