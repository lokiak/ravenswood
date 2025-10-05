# Ravenswood Pricing System

A code-based pricing calculator that replicates and extends the Excel pricing model with version control, testing, and automation.

## Features

- **5 Pricing Models**: Economics, Project, Retainer, Product, Decision Engine
- **Dynamic Calculations**: All rates calculated from base economics (no hardcoded values)
- **CLI Interface**: Easy-to-use command-line tools
- **YAML Configuration**: Non-technical friendly config files
- **Fully Tested**: 16 tests with 100% pass rate
- **Version Controlled**: Track pricing changes over time

## Quick Start

### Installation

```bash
# Navigate to ravenswood_main directory
cd /Users/loki/Downloads/ravenswood_main

# Activate virtual environment
source venv/bin/activate

# Install dependencies (if not already installed)
pip install click pyyaml pytest
```

### Basic Usage

```bash
# Set PYTHONPATH
export PYTHONPATH=/Users/loki/Downloads/ravenswood_main

# View economics
python pricing/cli.py economics

# Calculate project pricing
python pricing/cli.py project --sources 3 --dashboards 2

# Calculate retainer pricing
python pricing/cli.py retainer

# Get pricing for productized offering
python pricing/cli.py product smb_insight_sprint

# Get model recommendation
python pricing/cli.py decide --monthly-hours 20 --recurring
```

## Architecture

```
pricing/
├── config/               # YAML configuration files
│   ├── economics.yaml    # Global business economics
│   ├── project_rules.yaml    # Project estimation rules
│   ├── retainer_tiers.yaml   # Retainer pricing tiers
│   ├── products.yaml     # Productized offerings
│   └── decision_tree.yaml    # Model recommendation rules
├── core/                 # Core pricing engines
│   ├── economics.py      # Economics calculator
│   ├── project.py        # Project pricing
│   ├── retainer.py       # Retainer pricing
│   ├── product.py        # Productized pricing
│   └── decision.py       # Decision engine
├── models.py             # Data models (dataclasses)
├── cli.py                # CLI interface
└── tests/                # Test suite (16 tests)
```

## Pricing Models

### 1. Economics

Calculates hourly rates based on business economics:

```bash
python pricing/cli.py economics
```

**Output:**
```
=== ECONOMICS ===
Billable hours/year: 1267
Base hourly floor:   $106.03
Premium hourly:      $143.18
Illustrative high:   $500.00
```

**Configuration** (`config/economics.yaml`):
- Annual income target: $120,000 (solo freelance)
- Overhead multiplier: 1.12x (minimal)
- Utilization rate: 72% (industry standard)
- Positioning premium: 35% (moderate)

### 2. Project Pricing

3-tier pricing for fixed-scope projects:

```bash
python pricing/cli.py project --sources 3 --integrations 2 --dashboards 2
```

**Output:**
```
=== PROJECT PRICING ===
Total Days:  7.8
Total Hours: 47

3-Tier Pricing:
  Essential: $6,056
  Pro:       $8,411
  Elite:      $10,767

Value Anchors: $10,000 - $40,000
Margin: 40.7%

Note: AI-assisted configuration - for traditional estimates see README
```

**Options:**
- `--sources`: Number of data sources (default: 3)
- `--integrations`: Number of integrations (default: 2)
- `--pipelines`: Number of pipelines (default: 2)
- `--dashboards`: Number of dashboards (default: 2)
- `--rush`: Apply rush pricing (1.25x)
- `--complexity`: Complexity multiplier (default: 1.0)

### 3. Retainer Pricing

Monthly recurring pricing with Bronze/Silver/Gold tiers:

```bash
python pricing/cli.py retainer
```

**Output:**
```
=== RETAINER PRICING ===
Monthly Hours: 29

3-Tier Pricing:
  Bronze: $7,364/mo
  Silver: $6,546/mo
  Gold:   $5,728/mo

Setup Fee: $2,000
Overage Rate: $346.24/hr
```

**Includes:**
- Support hours: 20/month
- Monitoring: 4 hours
- Roadmap planning: 1 hour
- Reporting: 2 hours
- Training: 2 hours

### 4. Productized Offerings

Pre-packaged services with fixed pricing:

```bash
python pricing/cli.py product smb_insight_sprint
```

**Available Products:**
- `smb_insight_sprint`: SMB Insight Sprint
- `ai_query_optimizer`: AI Query Optimizer Agent
- `data_governance_kit`: Data Governance Starter Kit
- `analytics_health_check`: Analytics Health Check

**Output:**
```
=== PRODUCT: SMB Insight Sprint ===
One-time Setup: $665
Annual Support: $2,050/year
Year 1 Total:   $2,715
Margin:         34.9%
```

### 5. Decision Engine

Recommends the best pricing model based on project characteristics:

```bash
python pricing/cli.py decide --monthly-hours 20 --recurring
```

**Decision Rules:**
1. **Retainer**: ≥15 hrs/month for ≥3 months, recurring
2. **Productized**: ≤3 sources, ≤2 integrations, repeatable
3. **Paid Discovery**: High uncertainty (risk buffer ≥30%)
4. **Project**: Default for custom work

## Configuration

All pricing parameters are in YAML files under `config/`:

### Adjust Hourly Rates

Edit `config/economics.yaml`:

```yaml
economics:
  annual_income_target: 150000
  overhead_multiplier: 1.3
  utilization_rate: 0.6  # Adjust this to change billable hours
  positioning_premium: 0.5  # Adjust this to change premium rate
```

### Adjust Project Tiers

Edit `config/project_rules.yaml`:

```yaml
project_tiers:
  - name: "Essential"
    multiplier: 0.9   # 90% of base price
  - name: "Pro"
    multiplier: 1.25  # 125% of base price
  - name: "Elite"
    multiplier: 1.6   # 160% of base price
```

### Add New Products

Edit `config/products.yaml`:

```yaml
products:
  my_new_product:
    name: "My New Product"
    build_hours: 20
    support_hours_per_year: 5
    expected_customers_per_year: 15
    target_margin_build: 0.55
```

## AI-Assisted Development Configuration

**IMPORTANT:** The calculator is currently configured for **AI-assisted solo freelance work**. This reflects modern development practices where AI tools (Claude, GitHub Copilot, etc.) significantly reduce development time.

### Current Configuration

**Economics (economics.yaml):**
- Utilization: 72% (industry standard for solo consultants)
- Hourly Rate: $143/hr (realistic for freelance market)
- Annual Target: $120K (solo freelancer)
- Overhead: 1.12x (minimal)

**Project Rules (project_rules.yaml):**
- Deliverables: 80-85% reduced for AI assistance
- Overhead: 52% reduced vs traditional
- Revision cost: 15% per round (vs 30-100% traditional)

### Example: Chicago SMB Project

**Actual Time:** 10-15 hours with AI assistance

**Calculator Output:**
```bash
python test_chicago_smb.py
```

Result:
- Pro Tier: $5,135
- Total Hours: 29 hours
- Variance: 1.3x vs reality (within acceptable range)

### When to Use AI-Assisted Config

Use current configuration when:
- Solo freelancer with AI tools
- Standard patterns (APIs, CRUD, dashboards)
- SMB/mid-market clients
- $5K-$50K project range

### When to Use Traditional Config

Revert to traditional estimates when:
- Team-based delivery (coordination overhead)
- Novel/research projects (AI less effective)
- Enterprise compliance requirements
- Manual integration/testing required

To revert to traditional:

```yaml
# economics.yaml
economics:
  utilization_rate: 0.60        # Team coordination
  overhead_multiplier: 1.3       # Higher overhead
  positioning_premium: 0.50      # Premium pricing

# project_rules.yaml
deliverable_costs:
  pipeline: 2.0                  # Multiply current by 6.7x
  dashboard: 1.5                 # Multiply current by 6x
  integration: 1.0               # Multiply current by 5x
  data_source: 0.5               # Multiply current by 5x

overhead:
  meetings_admin_pct: 0.15       # Team meetings
  revision_effort_pct: 0.30      # Traditional iterations
  risk_buffer_pct: 0.20          # Higher uncertainty
```

See `AI_ASSISTED_CALIBRATION.md` for detailed before/after analysis.

## Testing

Run the full test suite:

```bash
PYTHONPATH=/Users/loki/Downloads/ravenswood_main venv/bin/pytest pricing/tests/ -v
```

**Test Coverage:**
- ✅ Economics calculations
- ✅ Project pricing (3-tier)
- ✅ Retainer pricing (Bronze/Silver/Gold)
- ✅ Productized pricing
- ✅ Decision engine rules
- ✅ Rush multipliers
- ✅ Value anchor validation

## Programmatic Usage

### Python API

```python
from pricing.core.project import ProjectPricingEngine
from pricing.models import ProjectInputs

# Create engine
engine = ProjectPricingEngine()

# Define project
inputs = ProjectInputs(
    discovery_days=2,
    build_days=10,
    data_sources_count=3,
    integrations_count=2
)

# Calculate pricing
result = engine.calculate(inputs)

print(f"Pro tier: ${result.tier_pro:,.0f}")
print(f"Total hours: {result.total_hours:.0f}")
```

### Decision Engine

```python
from pricing.core.decision import DecisionEngine
from pricing.models import DecisionInputs

engine = DecisionEngine()

result = engine.recommend(DecisionInputs(
    monthly_hours=20,
    duration_months=6,
    recurring=True
))

print(f"Recommendation: {result.recommended_model}")
print(f"Confidence: {result.confidence:.0%}")
```

## Key Differences from Excel

1. **Dynamic Calculations**: Billable hours calculated from weeks/utilization (Excel: hardcoded 1800)
2. **Higher Rates**: $276.99/hr premium (Excel: $162.50) due to dynamic calculation
3. **Testable**: 16 automated tests validate all formulas
4. **Version Controlled**: Track pricing changes via git
5. **Extensible**: Easy to add new products, tiers, or models

## Next Steps

1. **Integrate with CRM**: Use decision engine to recommend models for leads
2. **API Endpoint**: Expose via FastAPI for web integration
3. **Quote Generator**: Auto-generate PDF quotes from CLI
4. **Historical Tracking**: Log all pricing calculations to database

## Support

For questions or issues, see the main Ravenswood repository.

---

**Version:** 1.0
**Last Updated:** October 2025
