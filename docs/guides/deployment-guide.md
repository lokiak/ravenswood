# Ravenswood BI Toolkit - Deployment Quick Start

**Goal:** Deploy tool-agnostic ETL pipelines with AI agent assistance

---

## WHAT YOU GET

**Ravenswood BI Toolkit** is a framework for building ETL data pipelines that:

- Works with ANY data source (APIs, databases, files)
- Works with ANY destination (Postgres, BigQuery, Snowflake, SQLite)
- Includes AI agents to help with:
  - Schema generation from samples
  - Data cleaning and normalization
  - SQL generation from natural language
  - Field mapping suggestions
  - Anomaly detection
- No vendor lock-in, no proprietary tools
- Fully customizable and extensible

---

## INSTALLATION OPTIONS

### Option 1: Install as Python Package (Recommended)

```bash
# Install toolkit
pip install ravenswood-toolkit[postgres]

# Or with multiple databases
pip install ravenswood-toolkit[all]  # Postgres + BigQuery + Snowflake
```

### Option 2: Clone and Use Locally

```bash
# Clone repo
git clone https://github.com/yourorg/ravenswood-toolkit.git
cd ravenswood-toolkit

# Install in development mode
pip install -e toolkit/

# Verify installation
ravenswood --version
```

### Option 3: Copy Specific Components

```bash
# Just need connectors?
cp -r ravenswood_main/toolkit/ravenswood/connectors my-project/

# Just need AI agents?
cp -r ravenswood_main/toolkit/ravenswood/ai_agents my-project/

# Just need quality checks?
cp -r ravenswood_main/toolkit/ravenswood/quality my-project/
```

---

## QUICK START: YOUR FIRST ETL PIPELINE

### Step 1: Initialize Project

```bash
# Create new ETL project
ravenswood init my-sales-pipeline
cd my-sales-pipeline

# Directory structure created:
# my-sales-pipeline/
# ├── config/
# │   ├── sources.yaml
# │   └── quality_tests.yaml
# ├── sql/
# │   ├── staging/
# │   ├── core/
# │   └── marts/
# ├── data/
# ├── .env
# └── Makefile
```

### Step 2: Configure Data Sources

```bash
# Interactive connector setup
ravenswood add-connector

# Prompt:
# > Which connector? [hubspot/stripe/salesforce/google-sheets/csv/custom]: hubspot
# > HubSpot API key: ***
# > Which objects? [deals,contacts,companies]: deals,contacts
# ✓ Added HubSpot connector to config/sources.yaml

# Or edit config/sources.yaml manually:
```

```yaml
sources:
  - name: hubspot
    enabled: true
    type: api
    connector: hubspot
    config:
      api_key: ${HUBSPOT_API_KEY}
      endpoints:
        - deals
        - contacts
```

### Step 3: Extract Data

```bash
# Run extraction
ravenswood extract

# Output:
# [EXTRACT] HubSpot deals...
# ✓ Extracted 1,523 deals
# [EXTRACT] HubSpot contacts...
# ✓ Extracted 8,947 contacts
# ✓ Saved to data/raw/hubspot_deals_20251004.json
# ✓ Saved to data/raw/hubspot_contacts_20251004.json
```

### Step 4: AI-Assisted Schema Generation

```bash
# Let AI analyze your data and generate schemas
ravenswood ai schema --from data/raw/hubspot_deals_20251004.json

# Output:
# > Analyzing 1,523 records...
# > Detected 23 columns
# > Suggested schema:
#
# CREATE TABLE staging.stg_hubspot_deals (
#     deal_id VARCHAR(50) PRIMARY KEY,
#     dealname VARCHAR(255) NOT NULL,
#     amount DECIMAL(12,2),
#     dealstage VARCHAR(50),
#     closedate TIMESTAMP,
#     ...
# );
#
# Save to sql/staging/stg_hubspot_deals.sql? [Y/n]: y
# ✓ Schema saved
# ✓ Added 5 quality checks to config/quality_tests.yaml
```

### Step 5: Load to Database

```bash
# Configure database connection in .env
echo "DATABASE_URL=postgresql://user:pass@localhost:5432/mydb" >> .env

# Load staged data
ravenswood load

# Output:
# [LOAD] Creating staging schema...
# [LOAD] Loading stg_hubspot_deals...
# ✓ Loaded 1,523 rows
# [LOAD] Loading stg_hubspot_contacts...
# ✓ Loaded 8,947 rows
```

### Step 6: AI-Assisted Data Cleaning

```bash
# Analyze data quality
ravenswood ai clean --table staging.stg_hubspot_contacts

# Output:
# > Analyzing staging.stg_hubspot_contacts (8,947 rows)...
#
# Found 3 issues:
#
# 1. email column: 234 invalid formats (2.6%)
#    Examples: 'notanemail', 'test@', '@example.com'
#    Suggested fix:
#      UPDATE staging.stg_hubspot_contacts
#      SET email = LOWER(TRIM(email))
#      WHERE email ~ '^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$';
#
# 2. phone column: 1,523 inconsistent formats (17.0%)
#    Examples: '(555) 123-4567', '555-123-4567', '5551234567'
#    Suggested fix:
#      UPDATE staging.stg_hubspot_contacts
#      SET phone = REGEXP_REPLACE(phone, '[^0-9]', '', 'g');
#
# 3. country column: 89 non-ISO codes (1.0%)
#    Examples: 'US', 'usa', 'United States' (should be 'USA')
#
# Generate SQL fixes? [y/N]: y
# ✓ Generated sql/fixes/fix_hubspot_contacts_20251004.sql
# ✓ Created git branch: fix/hubspot-contacts-cleaning
#
# Apply fixes now? [y/N]: y
# ✓ Applied fixes (234 emails, 1,523 phones, 89 countries normalized)
```

### Step 7: AI-Assisted Transformations

```bash
# Generate transformation SQL from natural language
ravenswood ai transform --prompt "Create a core customers table that combines contacts and deals, deduplicated by email"

# Output:
# > Analyzing available tables...
# > Found: staging.stg_hubspot_contacts, staging.stg_hubspot_deals
# > Generating SQL...
#
# ✓ Generated sql/core/core_customers.sql:

# sql/core/core_customers.sql
CREATE TABLE core.customers AS
WITH deduplicated_contacts AS (
    SELECT DISTINCT ON (email)
        contact_id,
        LOWER(TRIM(email)) as email,
        CONCAT(firstname, ' ', lastname) as full_name,
        phone,
        country,
        createdate
    FROM staging.stg_hubspot_contacts
    WHERE email IS NOT NULL
    ORDER BY email, createdate DESC
),
contact_deals AS (
    SELECT
        c.email,
        COUNT(d.deal_id) as deal_count,
        SUM(d.amount) as total_deal_value,
        MAX(d.closedate) as last_deal_date
    FROM deduplicated_contacts c
    LEFT JOIN staging.stg_hubspot_deals d
        ON c.email = d.contact_email
    GROUP BY c.email
)
SELECT
    c.*,
    COALESCE(cd.deal_count, 0) as deal_count,
    COALESCE(cd.total_deal_value, 0) as lifetime_value,
    cd.last_deal_date
FROM deduplicated_contacts c
LEFT JOIN contact_deals cd ON c.email = cd.email;
```

### Step 8: Run Full Pipeline

```bash
# Run complete ETL pipeline
ravenswood run

# Output:
# [PHASE 1/5] EXTRACT
# ✓ HubSpot: 10,470 records
#
# [PHASE 2/5] STAGE
# ✓ Loaded 10,470 rows to 2 tables
#
# [PHASE 3/5] TRANSFORM
# ✓ Running staging models...
# ✓ Running core models...
# ✓ Running marts models...
#
# [PHASE 4/5] QUALITY CHECKS
# ✓ 12/15 checks passed (80.0%)
# WARNING: 3 Tier-0 failures
#   - core.customers.email_uniqueness: 23 duplicates
#
# [PHASE 5/5] FINALIZE
# ✓ VACUUM ANALYZE complete
# ✓ Pipeline completed in 47.3s
```

### Step 9: Quality Reporting

```bash
# Generate HTML quality report
ravenswood quality --report html

# Opens: data/reports/quality_report_20251004.html
# Shows:
# - Data freshness by table
# - Completeness metrics
# - Validation failures
# - Trend charts
```

---

## AI AGENT USAGE EXAMPLES

### Schema Generation

```bash
# From CSV file
ravenswood ai schema --from data/sample.csv --output sql/staging/customers.sql

# From JSON file
ravenswood ai schema --from data/raw/api_response.json

# From existing database table
ravenswood ai schema --table source_db.raw_data --reverse-engineer
```

### Field Mapping

```bash
# Suggest mappings between schemas
ravenswood ai map \
  --source staging.stg_hubspot_contacts \
  --target core.customers \
  --output sql/core/core_customers.sql

# Output:
# > Analyzing schemas...
# > Suggested 8 mappings:
#
# 1. firstname + lastname → full_name
#    CONCAT(firstname, ' ', lastname)
#    Confidence: 95%
#
# 2. email → email_address
#    LOWER(TRIM(email))
#    Confidence: 99%
#
# 3. phone → phone_number
#    REGEXP_REPLACE(phone, '[^0-9]', '', 'g')
#    Confidence: 92%
#
# Accept all? [y/N]: y
# ✓ Generated SQL transformation
```

### SQL Generation

```bash
# Natural language to SQL
ravenswood ai sql --prompt "Show me monthly revenue by customer segment for the last 12 months"

# Output SQL:
SELECT
    DATE_TRUNC('month', t.transaction_date) as month,
    c.segment,
    COUNT(DISTINCT c.customer_id) as customers,
    SUM(t.amount) as revenue,
    AVG(t.amount) as avg_transaction
FROM core.transactions t
JOIN core.customers c ON t.customer_id = c.customer_id
WHERE t.transaction_date >= CURRENT_DATE - INTERVAL '12 months'
GROUP BY 1, 2
ORDER BY 1 DESC, 2;

# Run it? [y/N]: y
# ✓ Saved to sql/marts/monthly_revenue_by_segment.sql
```

### Anomaly Detection

```bash
# Detect anomalies in your data
ravenswood ai anomalies --table core.transactions

# Output:
# > Analyzing transactions (125,394 rows)...
#
# Found 3 anomalies:
#
# 1. OUTLIER: 15 transactions with amount > $50,000 (3 std dev)
#    Dates: 2024-09-15 to 2024-10-01
#    Recommendation: Review large transactions
#
# 2. TREND BREAK: Daily transaction count dropped 87% on 2024-09-20
#    Expected: ~450/day, Actual: 58
#    Recommendation: Check for data pipeline issues
#
# 3. PATTERN: Duplicate transaction_ids detected (234 duplicates)
#    Recommendation: Add uniqueness constraint
```

---

## TECHSTACK-AGNOSTIC USAGE

### Different Databases

```bash
# Postgres (default)
export DATABASE_URL=postgresql://localhost/mydb
ravenswood run

# SQLite (local development)
export DATABASE_URL=sqlite:///local.db
ravenswood run

# BigQuery
export DATABASE_URL=bigquery://project-id/dataset
ravenswood run --adapter bigquery

# Snowflake
export DATABASE_URL=snowflake://account/database/schema
ravenswood run --adapter snowflake
```

### Different Orchestrators

```bash
# Run with Airflow
from ravenswood.pipeline import Pipeline

def extract_task():
    pipeline = Pipeline()
    return pipeline.extract()

def load_task():
    pipeline = Pipeline()
    return pipeline.load()

# Airflow DAG
extract >> load >> transform >> quality

# Run with Prefect
from prefect import flow
from ravenswood.pipeline import Pipeline

@flow
def etl_flow():
    pipeline = Pipeline()
    result = pipeline.run()
    return result

# Run with GitHub Actions
# .github/workflows/etl.yml
- name: Run ETL
  run: |
    pip install ravenswood-toolkit
    ravenswood run
```

---

## PROGRAMMATIC USAGE

### Python API

```python
from ravenswood.pipeline import Pipeline
from ravenswood.connectors import HubSpotConnector
from ravenswood.ai_agents import CleanerAgent, SQLGenerator

# Manual pipeline control
pipeline = Pipeline(lookback_days=30)

# Extract
hubspot = HubSpotConnector(config={'api_key': 'xxx'})
data = hubspot.extract(endpoints=['deals'])

# AI-assisted cleaning
cleaner = CleanerAgent(api_key='sk-xxx')
issues = cleaner.analyze_dataframe(data['deals'])
cleaned_data = cleaner.apply_fixes(data['deals'], issues)

# AI-generated SQL
generator = SQLGenerator(api_key='sk-xxx')
sql = generator.generate(
    prompt="Deduplicate by email, keep most recent",
    dataframe=cleaned_data
)

# Load to database
pipeline.load_dataframe(cleaned_data, 'staging.deals')
```

### Custom Connectors

```python
from ravenswood.connectors import BaseConnector

class MyCustomAPIConnector(BaseConnector):
    """Connector for custom internal API"""

    def extract(self, **kwargs):
        """Extract data from custom API"""
        url = f"{self.config['base_url']}/api/v1/data"
        response = self._make_request('GET', url)
        data = response.json()

        # Save raw data
        self.save_raw(data['records'], 'my_endpoint')

        return {'my_endpoint': data['records']}

    def get_schema(self):
        """Return expected schema"""
        return {
            'required': ['id', 'name', 'created_at'],
            'columns': {
                'id': 'VARCHAR(50)',
                'name': 'VARCHAR(255)',
                'created_at': 'TIMESTAMP'
            }
        }

# Use it
from ravenswood.pipeline import Pipeline

pipeline = Pipeline()
pipeline.register_connector('my_api', MyCustomAPIConnector)
pipeline.run()
```

---

## DEPLOYMENT SCENARIOS

### Scenario 1: Solo Consultant Building Client BI

```bash
# Create client project
ravenswood init acme-corp-bi
cd acme-corp-bi

# Add their data sources
ravenswood add-connector --type salesforce
ravenswood add-connector --type quickbooks
ravenswood add-connector --type google-sheets

# Use AI to accelerate development
ravenswood ai schema --from-connector salesforce
ravenswood ai map --auto
ravenswood ai clean --all

# Run pipeline
ravenswood run

# Generate client deliverables
ravenswood export --format metabase  # Export to Metabase
ravenswood docs --generate           # Generate documentation
```

### Scenario 2: Startup Building Internal BI

```bash
# Install toolkit
pip install ravenswood-toolkit[postgres]

# Create project
ravenswood init internal-analytics
cd internal-analytics

# Add internal sources
ravenswood add-connector --type custom --name internal_api
ravenswood add-connector --type postgres --name production_db

# Set up scheduled runs (GitHub Actions)
ravenswood schedule --cron "0 2 * * *"  # Daily at 2am

# Monitor quality
ravenswood quality --alerts slack --webhook $SLACK_URL
```

### Scenario 3: Agency Managing Multiple Clients

```bash
# Create template project
ravenswood init client-template --template
cd client-template

# Customize for each client
for client in acme-corp beta-inc gamma-llc; do
    cp -r client-template $client-bi
    cd $client-bi
    # Configure client-specific sources
    ravenswood add-connector --interactive
    cd ..
done

# Run all clients
for client in acme-corp beta-inc gamma-llc; do
    cd $client-bi
    ravenswood run
    cd ..
done
```

---

## NEXT STEPS

1. **Try the Quick Start:** Follow Step 1-9 above with your data
2. **Read Full Docs:** See `docs/AI_AGENTS_GUIDE.md` for AI agent details
3. **Customize:** Add your own connectors, transformations, quality checks
4. **Deploy:** Use GitHub Actions, Airflow, or Prefect for scheduling
5. **Contribute:** Submit connectors, agents, or improvements to the toolkit

---

## SUPPORT

- Documentation: `/docs`
- Issues: GitHub Issues
- Examples: `/toolkit/examples`
- API Reference: `/docs/API.md`

---

**Ready to build tool-agnostic ETL pipelines with AI assistance?**

```bash
pip install ravenswood-toolkit
ravenswood init my-first-pipeline
```
