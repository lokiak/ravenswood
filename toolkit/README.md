# Ravenswood BI Toolkit

**Tool-agnostic ETL data pipelines with AI assistance**

Build production-ready data pipelines that work with any data source, any destination, and any orchestrator - with AI agents to accelerate development.

---

## Features

- **Universal Connectors**: Works with any API, database, or file format
- **Database Agnostic**: Deploy to Postgres, BigQuery, Snowflake, or SQLite
- **AI-Assisted Development**: Auto-generate schemas, clean data, and write SQL with AI agents
- **Data Quality Built-in**: Comprehensive quality checks and validation
- **No Vendor Lock-in**: Pure Python, no proprietary tools
- **Production Ready**: Retry logic, rate limiting, error handling included

---

## Quick Start

### Installation

```bash
# Basic installation
pip install ravenswood-toolkit

# With Postgres support
pip install ravenswood-toolkit[postgres]

# With all database adapters
pip install ravenswood-toolkit[all]
```

### Create Your First Pipeline

```bash
# Initialize new project
ravenswood init my-etl-project
cd my-etl-project

# Add data source
ravenswood add-connector --type hubspot

# Run pipeline
ravenswood run
```

---

## AI Agents

### Schema Generator

Analyze sample data and auto-generate schemas:

```bash
ravenswood ai schema --from data/sample.csv --output sql/staging/customers.sql
```

### Data Cleaner

Find and fix data quality issues:

```bash
ravenswood ai clean --file data/customers.csv
```

Output:
```
Found 3 issues:
  - email: 234 invalid formats
  - phone: 1,523 inconsistent formats
  - country: 89 non-ISO codes

Generate fixes? [y/N]: y
✓ Generated SQL fixes
```

### SQL Generator

Generate SQL from natural language:

```bash
ravenswood ai sql --prompt "Show monthly revenue by customer segment"
```

---

## Architecture

```
Data Sources → Extract → Stage → Transform → Quality Checks → Destination
                ↓         ↓          ↓             ↓
            Raw JSON   Staging   Core/Marts    Validated
```

**Components:**
- **Connectors**: Extract from APIs, databases, files
- **Pipeline**: Orchestrate extract → transform → load
- **Quality**: Validate freshness, completeness, uniqueness
- **Cleaning**: Normalize emails, phones, addresses
- **AI Agents**: Auto-generate code and suggest fixes

---

## Supported Data Sources

**APIs:**
- HubSpot CRM
- Stripe Payments
- Salesforce (via connector)
- Google Sheets (via connector)
- Custom REST APIs (via BaseConnector)

**Databases:**
- PostgreSQL
- MySQL (via connector)
- MongoDB (via connector)
- Any SQL database (via SQLAlchemy)

**Files:**
- CSV
- JSON
- Parquet
- Excel

---

## Supported Destinations

- **PostgreSQL** (default)
- **SQLite** (local development)
- **BigQuery** (Google Cloud)
- **Snowflake** (data warehouse)
- **Redshift** (AWS)
- **Any SQLAlchemy-compatible database**

---

## Programmatic Usage

```python
from ravenswood.pipeline import Pipeline
from ravenswood.connectors.hubspot import HubSpotConnector
from ravenswood.ai_agents import SchemaGenerator, CleanerAgent

# Create pipeline
pipeline = Pipeline()

# Extract data
hubspot = HubSpotConnector(config={'api_key': 'xxx'})
data = hubspot.extract(endpoints=['deals', 'contacts'])

# AI-assisted schema generation
schema_gen = SchemaGenerator(api_key='sk-xxx')
schema = schema_gen.analyze_dataframe(data['deals'])

# AI-assisted data cleaning
cleaner = CleanerAgent(api_key='sk-xxx')
issues = cleaner.analyze_dataframe(data['deals'])
clean_data = cleaner.apply_fixes(data['deals'], issues)

# Load to database
pipeline.load_dataframe(clean_data, 'staging.deals')

# Run transformations
pipeline.transform()

# Quality checks
pipeline.quality_checks()
```

---

## Custom Connectors

Extend with your own data sources:

```python
from ravenswood.connectors import BaseConnector

class MyAPIConnector(BaseConnector):
    """Custom API connector"""

    def extract(self, **kwargs):
        """Extract data from API"""
        response = self._make_request('GET', f'{self.config["base_url"]}/data')
        return response.json()

    def get_schema(self):
        """Define expected schema"""
        return {
            'required': ['id', 'name'],
            'columns': {
                'id': 'VARCHAR(50)',
                'name': 'VARCHAR(255)'
            }
        }

# Use it
pipeline = Pipeline()
pipeline.register_connector('my_api', MyAPIConnector)
```

---

## Configuration

Projects use YAML configuration files:

**config/sources.yaml:**
```yaml
sources:
  - name: hubspot
    enabled: true
    type: api
    config:
      api_key: ${HUBSPOT_API_KEY}
      endpoints:
        - deals
        - contacts
```

**config/quality_tests.yaml:**
```yaml
tables:
  - name: core_customers
    tier: 0
    checks:
      - type: freshness
        max_age_minutes: 60
      - type: uniqueness
        columns: [customer_id]
```

---

## Development

```bash
# Clone repository
git clone https://github.com/yourusername/ravenswood-toolkit.git
cd ravenswood-toolkit/toolkit

# Install in development mode
pip install -e ".[dev]"

# Run tests
pytest

# Format code
black ravenswood/

# Type checking
mypy ravenswood/
```

---

## Documentation

- [Full Documentation](https://ravenswood.data/docs)
- [AI Agents Guide](../docs/AI_AGENTS_GUIDE.md)
- [Creating Connectors](../docs/CREATING_CONNECTORS.md)
- [Deployment Guide](../docs/DEPLOYMENT.md)
- [Examples](./examples/)

---

## License

MIT License - see [LICENSE](../LICENSE)

---

## Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/ravenswood-toolkit/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/ravenswood-toolkit/discussions)
- **Email**: loki@ravenswood.data

---

**Built with ❤️ for data engineers who value simplicity and flexibility**
