# Ravenswood Handoff Checklist

This checklist ensures a smooth handoff from consultant to client team.

---

## Pre-Handoff (1 Week Before)

### **Documentation Review**
- [ ] Review README.md with client
- [ ] Walk through ARCHITECTURE.md
- [ ] Review RUNBOOK_TEMPLATE.md
- [ ] Explain TROUBLESHOOTING.md common issues

### **Credentials & Access**
- [ ] All API keys documented in `.env.example`
- [ ] Database credentials stored securely
- [ ] Metabase admin credentials shared
- [ ] GitHub repository access granted
- [ ] Slack webhook URL configured (if applicable)

### **Code Review**
- [ ] All SQL models have comments
- [ ] Python code follows conventions
- [ ] No hardcoded secrets in code
- [ ] All TODO items documented

---

## Handoff Session (2 Hours)

### **Part 1: System Overview (30 min)**

**Demo Flow**:
1. Open Metabase dashboard
2. Show key metrics (revenue, customers, pipeline)
3. Explain data freshness indicators
4. Walk through drill-down capabilities

**Architecture Walkthrough**:
1. Show data flow diagram
2. Explain 3 layers (staging, core, marts)
3. Review quality check framework
4. Demonstrate alerting (trigger a test alert)

### **Part 2: Running the Pipeline (30 min)**

**Live Demo**:
```bash
# 1. Check configuration
cat config/sources.yaml
cat config/quality_tests.yaml

# 2. Run full pipeline
make run

# 3. Review logs
tail -f logs/ravenswood_*.log

# 4. Check results in Metabase
open http://localhost:3000

# 5. Run quality checks
make quality
```

**Common Commands**:
```bash
make run              # Full pipeline
make quality          # Quality checks only
make health-report    # Generate HTML report
make logs             # View Docker logs
make shell            # Database shell
make test             # Run unit tests
```

### **Part 3: Troubleshooting (30 min)**

**Walkthrough Common Issues**:

1. **Pipeline fails on extract**
   - Check API keys in `.env`
   - Verify rate limits not exceeded
   - Review `data/raw/` for partial extracts

2. **Quality checks fail**
   - Review `data/reports/quality_checks_*.json`
   - Check if thresholds are too strict
   - Examine failing rows: `make shell`

3. **Dashboard shows old data**
   - Check `_extracted_at` timestamps
   - Verify GitHub Actions workflow running
   - Manual refresh: `make run`

4. **Database connection issues**
   - Restart Docker: `make restart`
   - Check credentials: `make env-check`
   - Verify Postgres running: `docker ps`

### **Part 4: Making Changes (30 min)**

**How to Add a New Metric**:

1. Write SQL in `sql/marts/your_metric.sql`
   ```sql
   DROP TABLE IF EXISTS marts.your_metric CASCADE;
   CREATE TABLE marts.your_metric AS
   SELECT
       DATE_TRUNC('month', date) AS month,
       SUM(amount) AS total
   FROM core.transactions
   GROUP BY 1;
   ```

2. Run transformation: `make run`

3. Create Metabase chart:
   - Open Metabase
   - New Question → SQL
   - `SELECT * FROM marts.your_metric`
   - Choose visualization
   - Save to dashboard

**How to Add a Quality Check**:

Edit `config/quality_tests.yaml`:
```yaml
- table: marts.your_metric
  checks:
    - name: freshness
      type: freshness
      max_age_hours: 24
```

Run: `make quality`

---

## Post-Handoff (1-4 Weeks)

### **Week 1: Monitoring**
- [ ] Client runs first pipeline independently
- [ ] Review quality check results together
- [ ] Adjust SLA thresholds if needed
- [ ] Answer any questions via Slack/Email

### **Week 2: First Iteration**
- [ ] Client adds first custom metric
- [ ] Client modifies existing dashboard
- [ ] Review code changes via PR
- [ ] Provide feedback

### **Week 3: Independence**
- [ ] Client handles a pipeline failure independently
- [ ] Client adds a quality check
- [ ] Client updates a data source

### **Week 4: Final Review**
- [ ] Review all changes made by client
- [ ] Discuss long-term maintenance plan
- [ ] Identify areas for future enhancement
- [ ] Transition to "on-call" support model

---

## Handoff Artifacts

Provide these files to client:

### **1. Environment File** (`.env`)
```
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=ravenswood
POSTGRES_USER=ravenswood
POSTGRES_PASSWORD=<actual_password>

HUBSPOT_API_KEY=<actual_key>
STRIPE_API_KEY=<actual_key>
SLACK_WEBHOOK_URL=<actual_url>
```

### **2. Runbook** (`RUNBOOK.md`)

Template: `docs/RUNBOOK_TEMPLATE.md`

Customize with:
- Client-specific table names
- Client-specific KPIs
- Client-specific escalation contacts

### **3. Access Document**

```markdown
# Ravenswood Access & Credentials

## Database
- Host: <postgres_host>
- Port: 5432
- Database: ravenswood
- User: ravenswood_readonly (for dashboards)
- User: ravenswood (for admin)

## Metabase
- URL: http://<host>:3000
- Admin: admin@company.com
- Password: <stored in 1Password>

## API Keys
- HubSpot: <stored in GitHub Secrets>
- Stripe: <stored in GitHub Secrets>

## Monitoring
- Slack channel: #data-alerts
- On-call rotation: <link to PagerDuty>
```

### **4. Change Log**

Document all customizations:
```markdown
# Ravenswood Customizations for [Client]

## Custom Connectors
- Salesforce connector added (src/connectors/salesforce.py)
- Custom CSV importer for legacy data

## Custom Metrics
- Customer churn rate (sql/marts/churn_rate.sql)
- Product mix analysis (sql/marts/product_mix.sql)

## Quality Checks
- Stricter email validation (99% threshold)
- Custom fraud detection rules

## Infrastructure
- Deployed to Heroku
- Postgres: Heroku Postgres Standard-0
- Metabase: Heroku Standard-1x dyno
```

---

## Support Plan

### **Lite Support** ($250-400/mo)
- Monitoring + alerting
- 2 fixes/month
- Email support (48h response)

### **Standard Support** ($500-900/mo)
- Everything in Lite
- Quarterly model refactor
- 1 new dashboard/month
- Slack support (24h response)

### **Plus Support** ($1.2k-2k/mo)
- Everything in Standard
- SLA on Tier-0 tables (4h response)
- Priority fixes
- Monthly strategy call

---

## Handoff Sign-Off

**Client Representative**: ___________________________  Date: __________

**Consultant**: ___________________________  Date: __________

**Notes**:

---

## Emergency Contacts

**Primary**: [Your Name] - [Email] - [Phone]  
**Secondary**: [Backup Name] - [Email] - [Phone]

**Availability**: Business hours (9am-5pm CT), Monday-Friday  
**After-hours**: Critical (Tier-0) failures only

---

**Questions after handoff?**  
Email: support@ravenswood.data  
Slack: #ravenswood-support
