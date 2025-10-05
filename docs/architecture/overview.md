# Ravenswood Architecture

## Overview

Ravenswood is a lightweight SMB analytics stack built on **Python + SQL + PostgreSQL**. It follows the **ELT pattern** (Extract, Load, Transform) with three data layers and built-in quality checks.

## Design Principles

1. **Minimal dependencies**: No proprietary tools. Just Python, SQL, and Postgres.
2. **Client-owned data**: Everything runs in the client's environment. No data leaves their control.
3. **Observable by default**: Every table has quality checks. Every run is logged.
4. **Handoff-friendly**: Clean SQL models, clear naming, documented contracts.
5. **Right-sized for SMB**: Runs on free tiers. No $10k/month SaaS bills.

---

## System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    DATA SOURCES                         │
│  HubSpot │ Stripe │ Google Sheets │ CSV/Excel │ ...    │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
           ┌─────────────────┐
           │   CONNECTORS    │  Python API wrappers
           │ (src/connectors)│  - Rate limiting
           │                 │  - Retry logic
           │                 │  - Schema validation
           └────────┬────────┘
                    │
                    ▼ Raw JSON
           ┌─────────────────┐
           │   data/raw/     │  Timestamped extracts
           └────────┬────────┘
                    │
                    ▼
           ┌─────────────────┐
           │  STAGING LAYER  │  Raw → Typed
           │   (stg_* tables)│  - Column selection
           └────────┬────────┘  - Type casting
                    │           - Minimal cleaning
                    ▼
           ┌─────────────────┐
           │   CORE LAYER    │  Cleaned Entities
           │  (core_* tables)│  - Deduplication
           └────────┬────────┘  - Normalization (email, phone, etc.)
                    │           - FK integrity
                    ▼
           ┌─────────────────┐
           │   MARTS LAYER   │  Business Metrics
           │ (marts_* tables)│  - Aggregations
           └────────┬────────┘  - KPIs
                    │           - Dashboard views
                    ▼
        ┌──────────────────────┐
        │   QUALITY CHECKS     │  Data validation
        │ (src/quality/checks) │  - Freshness
        └──────────────────────┘  - Completeness
                    │              - Uniqueness
                    │              - Validity
                    ▼
        ┌──────────────────────┐
        │      METABASE        │  BI dashboards
        │   (localhost:3000)   │  Auto-refreshed
        └──────────────────────┘
```

---

## Data Layers

### **1. Staging Layer** (`staging.*`)

**Purpose**: Raw data from sources with minimal transformation.

**Tables**: `stg_{source}_{endpoint}`

**Transformations**:
- Type casting (string → numeric, timestamp)
- Column renaming (API fields → readable names)
- NULL handling

**Example**:
```sql
-- staging.stg_hubspot_deals
SELECT
    id::VARCHAR AS deal_id,
    dealname::VARCHAR AS deal_name,
    amount::NUMERIC AS amount,
    TO_TIMESTAMP(closedate::BIGINT / 1000) AS close_date
FROM staging.stg_hubspot_deals_raw
```

**Rules**:
- ✅ Idempotent (can re-run safely)
- ✅ 1:1 with source data (no filtering)
- ❌ No joins or aggregations
- ❌ No business logic

---

### **2. Core Layer** (`core.*`)

**Purpose**: Clean, deduplicated entity tables.

**Tables**: `core_{entity}` (e.g., `core_customers`, `core_transactions`)

**Transformations**:
- **Deduplication**: One row per entity
- **Normalization**: Apply cleaning rules
  - Email: `LOWER(TRIM(email))`
  - Phone: strip non-digits
  - Country: ISO codes (US/USA → USA)
- **FK integrity**: All foreign keys valid
- **Merge sources**: Combine HubSpot + Stripe → one customer table

**Example**:
```sql
-- core.core_customers
WITH deduplicated AS (
    SELECT
        LOWER(TRIM(email)) AS email,
        first_name,
        last_name,
        ROW_NUMBER() OVER (PARTITION BY LOWER(TRIM(email)) ORDER BY created_at) AS rn
    FROM staging.stg_hubspot_contacts
)
SELECT
    MD5(email)::UUID AS customer_id,  -- Stable ID
    email,
    first_name,
    last_name
FROM deduplicated
WHERE rn = 1  -- Keep earliest record
```

**Rules**:
- ✅ Primary keys enforced
- ✅ Foreign keys validated
- ✅ One "source of truth" per entity
- ❌ No aggregations (that's for marts)

---

### **3. Marts Layer** (`marts.*`)

**Purpose**: Business metrics and dashboard views.

**Tables**: `marts_{domain}_{metric}` (e.g., `marts_revops_monthly_revenue`)

**Transformations**:
- **Aggregations**: SUM, AVG, COUNT
- **Time windows**: daily, weekly, monthly
- **Growth metrics**: MoM, YoY, moving averages
- **Business logic**: CAC, LTV, win rates

**Example**:
```sql
-- marts.revenue_by_month
SELECT
    DATE_TRUNC('month', transaction_date) AS month,
    SUM(amount) AS revenue_total,
    COUNT(DISTINCT customer_id) AS customer_count,
    revenue_total / customer_count AS revenue_per_customer
FROM core.transactions
WHERE status = 'succeeded'
GROUP BY 1
```

**Rules**:
- ✅ Dashboard-ready (no further transforms needed)
- ✅ Documented in KPI dictionary
- ✅ Tested for freshness and completeness

---

## Data Quality Framework

### **Quality Check Types**

| Check Type | What It Validates | Example |
|------------|-------------------|---------|
| **Freshness** | Data recency | "Last update ≤60 min ago" |
| **Completeness** | Non-null values | "Email is non-null in ≥98% of rows" |
| **Uniqueness** | Duplicate detection | "customer_id is 100% unique" |
| **Validity** | Format/range checks | "Email matches regex", "Amount ≥0" |
| **Foreign Key** | Referential integrity | "All deal.customer_id exist in customers" |
| **Anomaly** | Statistical outliers | "Row count within 3σ of 30-day avg" |

### **Tier System**

- **Tier-0 (Critical)**: Mission-critical tables. SLA: ≤60 min freshness, ≥98% pass rate. Alerts immediately.
- **Tier-1 (Important)**: Supporting tables. SLA: ≤24 hr freshness, ≥95% pass rate. Daily digest.
- **Tier-2 (Nice-to-have)**: Reference data. SLA: ≤7 days freshness, ≥90% pass rate. Weekly review.

### **Alerting Flow**

```
Quality Check Fails
       ↓
Check config has alert_on_fail: true?
       ↓
Send to Slack/Email
       ↓
Human reviews failure
       ↓
Option A: Fix manually
Option B: AI suggests fix → PR → Human approves
```

---

## Pipeline Orchestration

### **Run Phases** (5 steps)

```python
# Phase 1: EXTRACT
for source in enabled_sources:
    connector.extract() → data/raw/*.json

# Phase 2: STAGE
for json_file in data/raw/:
    load_to_staging_table()

# Phase 3: TRANSFORM
for sql_file in [staging/, core/, marts/]:
    execute_sql(sql_file)

# Phase 4: QUALITY
for table in [tier_0, tier_1, tier_2]:
    run_quality_checks()
    if tier_0_fails: alert_immediately()

# Phase 5: FINALIZE
vacuum_analyze()
log_run_summary()
```

### **Scheduling Options**

1. **Local cron** (dev/testing):
   ```bash
   0 6 * * * cd /path/to/ravenswood && make run
   ```

2. **GitHub Actions** (production):
   - Runs on free tier (2000 min/month)
   - Secrets stored securely
   - Alerts on failure
   - See `.github/workflows/daily_refresh.yml`

3. **Prefect/Dagster** (optional, later):
   - For complex dependencies
   - Requires paid hosting

---

## Configuration Files

### **`config/sources.yaml`**

Defines data sources and endpoints:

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

### **`config/quality_tests.yaml`**

Defines quality checks per table:

```yaml
tier_0_tables:
  - table: core_customers
    checks:
      - name: freshness
        type: freshness
        max_age_minutes: 60
      - name: email_validity
        type: validity
        column: email
        rule: regex
        pattern: "^[a-zA-Z0-9._%+-]+@..."
```

---

## Security Model

### **Secrets Management**

- **Local dev**: `.env` file (gitignored)
- **Production**: GitHub Secrets or secrets manager (Doppler, 1Password)

**Never**:
- ❌ Commit API keys to Git
- ❌ Log sensitive data
- ❌ Store raw PII in repos

### **Data Residency**

- All data stays in client's PostgreSQL database
- No data sent to 3rd parties (except source APIs)
- Optional: PII tokenization (hash emails/phones before storage)

### **Access Control**

- **Metabase**: Row-level security via SQL filters
- **Postgres**: Read-only user for dashboards
- **API keys**: Scoped to minimum permissions

---

## Deployment Models

### **1. Local (Default)**

- Runs on your laptop
- Good for: Development, demos, tiny clients
- Cost: $0

### **2. Client-Hosted (Recommended)**

Deploy to client's infrastructure:

**Option A: Heroku/Render/Railway**
- Managed Postgres ($7-25/mo)
- GitHub Actions for scheduling (free)
- Metabase on same platform ($7-10/mo)
- **Total: $15-35/mo**

**Option B: AWS/GCP/Azure**
- RDS/Cloud SQL for Postgres
- ECS/Cloud Run for containers
- EventBridge/Cloud Scheduler for cron
- **Total: $30-100/mo**

### **3. Your Hosted (Multi-Tenant)**

Future option if productizing:
- One Postgres instance, multiple schemas
- Row-level security for isolation
- Requires audit + compliance hardening

---

## Monitoring & Observability

### **What We Track**

1. **Pipeline runs**:
   - Run ID, status, duration
   - Records extracted/staged/transformed
   - Stored in `marts.pipeline_runs`

2. **Quality checks**:
   - Pass/fail per check
   - Details (row counts, error messages)
   - Stored in `marts.quality_check_log`

3. **Table stats**:
   - Row counts, freshness, size
   - Query: `pg_stat_user_tables`

### **Alerts**

- **Immediate** (Tier-0 failures): Slack webhook
- **Daily digest** (Tier-1 failures): Email
- **Weekly report**: All metrics + trends

---

## Extending Ravenswood

### **Adding a New Data Source**

1. Create connector in `src/connectors/{source}.py`
2. Inherit from `BaseConnector`
3. Implement `extract()` and `get_schema()`
4. Add to `config/sources.yaml`
5. Add staging SQL in `sql/staging/stg_{source}_{endpoint}.sql`

### **Adding a New Metric**

1. Write SQL in `sql/marts/{domain}/{metric}.sql`
2. Add to KPI dictionary:
   ```sql
   INSERT INTO marts.kpi_dictionary (kpi_name, sql_template, owner_email)
   VALUES ('new_metric', 'SELECT ...', 'ops@example.com');
   ```
3. Create Metabase chart pointing to new table

### **Adding Quality Checks**

1. Edit `config/quality_tests.yaml`:
   ```yaml
   - table: my_new_table
     checks:
       - name: my_check
         type: completeness
         columns: [critical_field]
   ```
2. Re-run `make quality`

---

## Performance Optimization

### **For Small Data (<1M rows)**

Default setup works great. No optimization needed.

### **For Medium Data (1M-10M rows)**

- Add indexes on filter/join columns
- Materialize slow queries as tables
- Partition large tables by date

### **For Large Data (>10M rows)**

- Use incremental loads (only new/changed records)
- Partition by year/month
- Consider columnar storage (DuckDB, ClickHouse)
- Move to Dagster for complex DAG

---

## Troubleshooting

**Pipeline fails with "connection refused"**
- Check Docker is running: `docker ps`
- Restart: `make down && make up`

**Quality checks all fail**
- Tables not created yet? Run `make run` first
- Check table names match in `quality_tests.yaml`

**Metabase can't connect**
- Wrong credentials? Check `.env` vs `docker-compose.yml`
- Postgres not ready? Wait 30s after `make up`

**Slow queries**
- Missing indexes? Check `EXPLAIN ANALYZE`
- Run `make shell` → `VACUUM ANALYZE`

---

## Further Reading

- [Handbook: Data Build Tool (dbt)](https://docs.getdbt.com)
- [Postgres Performance Tuning](https://wiki.postgresql.org/wiki/Performance_Optimization)
- [Metabase Documentation](https://www.metabase.com/docs/latest)

---

**Questions?** Open an issue or email: loki@ravenswood.data
