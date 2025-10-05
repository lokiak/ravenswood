# Ravenswood

**Custom dashboards that stay correct—fast.**

Ravenswood is a lightweight SMB analytics toolkit that ships live dashboards in 10 days, with plug-and-play pipelines, opinionated data-quality tests, and auto-fix PRs—all right-sized for SMB budgets and staff.

---

## What You Get

**In 10 business days:**
- ✅ Connected data sources (HubSpot, Stripe, Sheets, or custom)
- ✅ Clean, tested data warehouse (PostgreSQL)
- ✅ Live RevOps dashboard (Metabase)
- ✅ Data health monitoring with Slack alerts
- ✅ Documented runbook for handoff

**What makes it different:**
- 🎯 **SMB-first:** Built for teams with 0-2 data people
- 🔧 **Minimal tech debt:** Python + SQL + Postgres. No proprietary tools.
- 🤖 **AI-assisted fixes:** Auto-generates SQL fix PRs with human approval
- 📊 **One source of truth:** KPI dictionary prevents "two people, two numbers"
- 🚀 **Fast handoff:** Full runbook + training included

---

## Quick Start (5 Minutes)

### Prerequisites
- macOS or Linux (Windows via WSL)
- Docker Desktop installed and running
- Python 3.11+
- Git

### Installation

```bash
# 1. Clone the repo
git clone https://github.com/yourorg/ravenswood.git
cd ravenswood

# 2. Copy environment template
cp .env.example .env

# 3. Edit config/sources.yaml with your API keys
nano config/sources.yaml  # Add HubSpot/Stripe keys

# 4. Run one-command install (starts Docker, loads data, sets up Metabase)
./install.sh

# 5. Open Metabase dashboard
open http://localhost:3000
# Default login: admin@ravenswood.local / changeme123
```

**That's it.** Your first dashboard should load in ~3 minutes.

---

## Architecture Overview

```
┌─────────────┐
│  Data       │  HubSpot, Stripe, Sheets, CSVs
│  Sources    │  
└──────┬──────┘
       │ extract.py (connectors)
       ▼
┌─────────────┐
│  Staging    │  stg_* tables (raw → typed)
│  Layer      │  Postgres schema: staging
└──────┬──────┘
       │ transform SQL
       ▼
┌─────────────┐
│  Core       │  core_* tables (cleaned entities)
│  Layer      │  Dedupe, normalize, enforce contracts
└──────┬──────┘
       │ business logic SQL
       ▼
┌─────────────┐
│  Marts      │  marts_revops, marts_finance
│  Layer      │  KPIs, aggregations, dashboards
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  Metabase   │  Auto-refreshed dashboards
│  Dashboard  │  http://localhost:3000
└─────────────┘
```

**Data Flow:**
1. **Extract:** `src/connectors/` pull from APIs → write JSON to `data/raw/`
2. **Stage:** `sql/staging/` models load raw → typed Postgres tables
3. **Clean:** `sql/core/` models apply rules, dedupe, normalize
4. **Marts:** `sql/marts/` models build KPIs for dashboards
5. **Quality:** `src/quality/checks.py` runs tests, alerts on failures
6. **Visualize:** Metabase reads from marts tables

---

## Configuration

### 1. Data Sources (`config/sources.yaml`)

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
        - companies
    
  - name: stripe
    enabled: true
    type: api
    config:
      api_key: ${STRIPE_API_KEY}
      endpoints:
        - charges
        - customers
  
  - name: local_csv
    enabled: false
    type: csv
    config:
      directory: ./data/uploads
```

### 2. Quality Tests (`config/quality_tests.yaml`)

```yaml
tables:
  - name: core_customers
    tier: 0  # Tier-0 = mission-critical
    checks:
      - type: freshness
        max_age_minutes: 60
      - type: completeness
        columns: [email, customer_id]
        min_non_null_pct: 98
      - type: uniqueness
        columns: [customer_id]
      - type: validity
        column: email
        regex: "^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\\.[a-zA-Z0-9-.]+$"
```

### 3. Environment Variables (`.env`)

```bash
# Database
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=ravenswood
POSTGRES_USER=ravenswood
POSTGRES_PASSWORD=changeme

# Metabase
METABASE_PORT=3000

# Data Sources
HUBSPOT_API_KEY=your_key_here
STRIPE_API_KEY=sk_test_your_key

# Alerts
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK
```

---

## Usage

### Run Full Pipeline
```bash
make run
# Or: python scripts/run_pipeline.py
```

### Run Quality Checks Only
```bash
make quality
# Or: python scripts/run_quality_checks.py
```

### Generate Data Health Report
```bash
make health-report
# Outputs: data/reports/health_report_YYYYMMDD.html
```

### Run Specific Connector
```bash
python -m src.connectors.hubspot
```

---

## Makefile Commands

```bash
make install          # Full install (Docker + deps + seed data)
make run              # Run full pipeline (extract → transform → load)
make quality          # Run all quality checks
make health-report    # Generate HTML health report
make test             # Run unit tests
make clean            # Remove temp data and logs
make logs             # Tail Docker logs
make shell            # Open psql shell
make metabase-reset   # Reset Metabase to defaults
```

---

## Dashboard Preview

**RevOps Starter Dashboard includes:**
- 📊 Leads → Opportunities → Revenue funnel
- 💰 Monthly Recurring Revenue (MRR/ARR)
- 📈 Customer Acquisition Cost (CAC) & Lifetime Value (LTV)
- ⏱️ Sales cycle time by stage
- 🎯 Win rate by source/rep
- 🚨 Data freshness indicators

**Custom tiles added in ~15 minutes** by editing `sql/marts/revops/*.sql`

---

## Data Quality Framework

### Five Core Checks (Applied to All Tables)

1. **Freshness:** `max_age` threshold (Tier-0: ≤60min, Tier-1: ≤24h)
2. **Completeness:** `min_non_null_pct` for critical columns (≥98%)
3. **Uniqueness:** Primary keys must be 100% unique
4. **Validity:** Regex/range checks (emails, phones, dates)
5. **Consistency:** Cross-table FK integrity

### Alerting
- **Tier-0 failures:** Immediate Slack alert (business hours SLA: 60min)
- **Tier-1 failures:** Daily digest email
- All checks logged to `data/reports/quality_log.csv`

---

## Cleaning Rules (Auto-Applied)

| Rule | Before | After |
|------|--------|-------|
| **Email normalization** | `John.Doe@EXAMPLE.com` | `john.doe@example.com` |
| **Phone normalization** | `(555) 123-4567` | `5551234567` |
| **Country codes** | `US`, `usa`, `United States` | `USA` (ISO 3166-1) |
| **Timezone** | Mixed local times | All stored as `timestamptz` (UTC) |
| **Null vs Empty** | `""`, `"N/A"`, `"null"` | `NULL` |

Custom rules added in `src/quality/rules.py`

---

## AI-Assisted Fixes (Optional)

When quality checks fail, Ravenswood can:
1. Analyze the failure pattern
2. Generate a SQL fix with explanation
3. Open a GitHub PR with diffs
4. Re-run tests after human approval

**Example PR:**
```sql
-- Fix: 847 rows with invalid emails in core_customers
-- Rationale: Apply regex validation, move invalids to quarantine table

UPDATE core_customers
SET email = LOWER(TRIM(email))
WHERE email ~ '^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$';

-- Move invalids to review queue
INSERT INTO quarantine_customers SELECT * FROM core_customers WHERE email !~ ...;
DELETE FROM core_customers WHERE email !~ ...;
```

Enable in `.env`: `AI_FIX_ENABLED=true` and `OPENAI_API_KEY=sk-...`

---

## Deployment

### Local (Default)
- Runs on your laptop
- Data in local Postgres container
- Good for: development, demos, small clients

### Client-Hosted (Recommended for Production)
- Deploy to client's Heroku/Render/Railway
- Use their managed Postgres (Supabase/RDS)
- Scheduled via GitHub Actions or Prefect Cloud
- Client owns all data and credentials

### Installation Guide: [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)

---

## Pricing & Offers

### SMB Insight Sprint ($2,500 - $5,000)
**10 business days:**
- Connect 1-3 data sources
- Install quality tests + alerts
- Deliver 6-10 fixes (2+ via AI PRs)
- Publish RevOps dashboard
- Full runbook + training session

### Monthly Care Plans
- **Lite** ($250-400/mo): Monitoring + 2 fixes/month
- **Standard** ($500-900/mo): + quarterly refactor + 1 new dashboard/month
- **Plus** ($1,200-2,000/mo): + SLA on Tier-0 tables + priority support

---

## Security & Compliance

### Data Handling
- ✅ **No PII in repos:** All credentials in `.env` (gitignored)
- ✅ **Client-owned data:** Postgres runs in their environment
- ✅ **Optional tokenization:** Hash emails/phones before storage
- ✅ **Audit trail:** All queries logged with timestamps

### Access Control
- Metabase supports row-level security (filter by user domain)
- Database users scoped to read-only for dashboards
- Admin access via encrypted env vars only

See [docs/SECURITY.md](docs/SECURITY.md) for full policy.

---

## Roadmap

### ✅ v0.1 (Current - MVP)
- HubSpot + Stripe connectors
- Core quality checks
- RevOps dashboard
- Docker Compose setup

### 🚧 v0.2 (Next 4 weeks)
- Google Sheets connector
- Salesforce connector
- Finance dashboard pack
- Fuzzy deduplication
- GitHub Actions scheduler

### 🔮 v0.3 (8 weeks)
- Advanced anomaly detection
- Lineage visualization
- Multi-client templates
- Operator self-serve wizards

---

## Support & Contributing

### Getting Help
- 📖 **Docs:** [docs/](docs/)
- 🐛 **Issues:** [GitHub Issues](https://github.com/yourorg/ravenswood/issues)
- 💬 **Discussions:** [GitHub Discussions](https://github.com/yourorg/ravenswood/discussions)

### Contributing
See [CONTRIBUTING.md](docs/CONTRIBUTING.md)

### License
MIT License - see [LICENSE](LICENSE)

---

## Testimonials

> *"We went from Excel hell to trustworthy dashboards in 8 days. Our board finally sees one revenue number."*  
> — **Sarah Chen, COO** @ TechCo (Series A)

> *"Ravenswood found $47K in billing leaks we didn't know existed. Paid for itself in week one."*  
> — **Mike Rodriguez, CFO** @ LogisticsCorp (Bootstrapped)

---

## Credits

Built by **Loki** ([LinkedIn](https://linkedin.com/in/yourprofile))  
Inspired by the Chicago Booth MBA program and years of startup data chaos.

**Tech Stack:**
- Python 3.11+
- PostgreSQL 15
- Metabase OSS
- Docker Compose

---

## FAQ

**Q: Do I need to know SQL?**  
A: Basic SQL helps, but not required. We provide templates and training.

**Q: Can I use Looker Studio instead of Metabase?**  
A: Yes! Export data to Google Sheets, connect Looker Studio. Guide: [docs/LOOKER_STUDIO.md](docs/LOOKER_STUDIO.md)

**Q: What if my data source isn't supported?**  
A: Custom connectors take ~2 days. We build it as part of your Sprint.

**Q: How much does it cost to run?**  
A: **$0-50/month** for typical SMB (GitHub Actions free tier + Supabase free tier + self-hosted Metabase)

**Q: Is this production-ready?**  
A: Yes for SMBs. For enterprise, contact us for audit + hardening.

---

**Ready to ship dashboards that stay correct?**  
📧 Email: loki@ravenswood.data  
🌐 Web: ravenswood.data  
📅 [Book a 15-min intro](https://calendly.com/ravenswood)