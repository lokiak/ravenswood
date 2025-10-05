# Repository Structure - Current vs Proposed

---

## CURRENT STRUCTURE (Mixed Purpose)

```
ravenswood_main/
├── src/                              # ETL toolkit (mixed with project)
│   ├── connectors/                   # Reusable
│   ├── pipeline.py                   # Reusable
│   ├── quality/                      # Reusable
│   └── utils/                        # Reusable
│
├── pricing/                          # Pricing calculator (separate concern)
│   ├── core/
│   ├── config/
│   ├── models.py
│   └── cli.py
│
├── config/                           # Project-specific configs
│   ├── sources.yaml
│   └── quality_tests.yaml
│
├── scripts/                          # Project-specific scripts
├── sql/                              # Project-specific SQL (missing)
├── data/                             # Project-specific data (missing)
├── tests/                            # Project-specific tests
├── docs/                             # Mixed documentation
│
├── cleaning_rules.py                 # Should be in src/
├── all_in_one_generator(1).py        # Utility script
├── test_chicago_smb.py               # Pricing test (misplaced)
└── test_before_after.py              # Pricing test (misplaced)

PROBLEMS:
✗ Toolkit and project-specific code mixed
✗ Can't easily deploy just the toolkit
✗ Pricing tests at root level
✗ No clear separation of concerns
✗ Hard to version toolkit separately
```

---

## PROPOSED STRUCTURE (Modular Deployment)

```
ravenswood_main/
│
├── toolkit/                          # ✓ DEPLOYABLE BI DEVELOPMENT KIT
│   ├── README.md                     # Toolkit-specific docs
│   ├── setup.py                      # pip installable!
│   ├── pyproject.toml
│   │
│   ├── ravenswood/                   # Core package
│   │   ├── __init__.py
│   │   │
│   │   ├── connectors/               # Data source connectors
│   │   │   ├── base.py              # ✓ Already tool-agnostic
│   │   │   ├── hubspot.py
│   │   │   ├── stripe.py
│   │   │   └── ... (extensible)
│   │   │
│   │   ├── pipeline/                 # ETL orchestration
│   │   │   ├── core.py              # Main Pipeline class
│   │   │   ├── extractors.py
│   │   │   ├── loaders.py
│   │   │   └── transformers.py
│   │   │
│   │   ├── quality/                  # Data quality framework
│   │   │   ├── checks.py
│   │   │   ├── rules.py
│   │   │   └── validators.py
│   │   │
│   │   ├── cleaning/                 # NEW: Data cleaning module
│   │   │   ├── rules.py             # From root cleaning_rules.py
│   │   │   ├── normalizers.py       # Email, phone, etc.
│   │   │   └── deduplication.py     # Fuzzy matching
│   │   │
│   │   ├── ai_agents/                # NEW: AI assistance for ETL
│   │   │   ├── base_agent.py
│   │   │   ├── schema_generator.py  # Auto-generate schemas
│   │   │   ├── mapping_assistant.py # Suggest field mappings
│   │   │   ├── cleaner_agent.py     # Suggest cleaning rules
│   │   │   └── sql_generator.py     # Generate SQL from NL
│   │   │
│   │   ├── utils/                    # Utilities
│   │   │   ├── config.py
│   │   │   ├── db.py                # NEW: Multi-DB adapter
│   │   │   ├── logging.py
│   │   │   └── secrets.py
│   │   │
│   │   └── cli/                      # NEW: CLI interface
│   │       ├── main.py              # Entry point
│   │       ├── init_project.py      # Scaffold projects
│   │       ├── add_connector.py     # Add data sources
│   │       └── ai_assist.py         # AI commands
│   │
│   ├── config/                       # Config templates
│   │   ├── sources.yaml.template
│   │   └── quality_tests.yaml.template
│   │
│   ├── scripts/                      # Utility scripts
│   │   ├── init_db.py
│   │   ├── run_pipeline.py
│   │   └── run_quality_checks.py
│   │
│   ├── tests/                        # Toolkit tests
│   │   ├── test_connectors/
│   │   ├── test_pipeline/
│   │   └── test_ai_agents/
│   │
│   └── examples/                     # Example implementations
│       ├── simple_etl/
│       └── multi_source_warehouse/
│
├── pricing/                          # ✓ SEPARATE PRICING MODULE
│   ├── README.md
│   ├── setup.py                      # pip installable separately!
│   ├── core/
│   ├── config/
│   ├── models.py
│   ├── cli.py
│   ├── tests/
│   └── examples/
│
├── projects/                         # ✓ PROJECT-SPECIFIC IMPLEMENTATIONS
│   │
│   ├── ravenswood_demo/              # Demo project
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
│   └── chicago_smb/                  # Client project example
│       └── ...
│
├── docs/                             # ✓ DOCUMENTATION
│   ├── ARCHITECTURE.md
│   ├── DEPLOYMENT.md
│   ├── AI_AGENTS_GUIDE.md           # NEW
│   ├── CREATING_CONNECTORS.md       # NEW
│   └── HANDOFF_CHECKLIST.md
│
├── README.md                         # Root README (overview)
├── Makefile                          # Root commands
└── .gitignore

BENEFITS:
✓ Clear separation: toolkit / pricing / projects
✓ Toolkit is pip installable
✓ Easy to deploy just what you need
✓ Each module independently versioned
✓ Example projects show usage patterns
✓ AI agents integrated for ETL assistance
```

---

## DEPLOYMENT COMPARISON

### CURRENT: To Deploy Toolkit

```bash
# Hard to separate toolkit from project-specific code
# User must manually:
1. Copy src/ folder
2. Copy config/ templates
3. Copy scripts/
4. Remove project-specific files
5. Set up imports
6. Install dependencies manually

# Result: Error-prone, time-consuming
```

### PROPOSED: To Deploy Toolkit

```bash
# Option 1: Install as package
pip install ravenswood-toolkit[postgres]
ravenswood init my-project

# Option 2: Install from source
pip install -e toolkit/
ravenswood init my-project

# Option 3: Copy specific modules
cp -r toolkit/ravenswood/connectors my-project/
cp -r toolkit/ravenswood/ai_agents my-project/

# Result: Fast, clean, reliable
```

---

## MODULE INDEPENDENCE

### Toolkit (ravenswood-toolkit)

**Can be used standalone:**
```bash
pip install ravenswood-toolkit
ravenswood init client-etl
ravenswood run
```

**Dependencies:**
- pandas
- sqlalchemy
- pyyaml
- click
- requests
- openai (for AI agents)

**Version:** 0.1.0 → Can evolve independently

### Pricing (ravenswood-pricing)

**Can be used standalone:**
```bash
pip install ravenswood-pricing
ravenswood-pricing project --sources 3
```

**Dependencies:**
- pyyaml
- click
- pytest

**Version:** 1.0.0 → Already stable

### Projects (Not Packaged)

**Uses toolkit:**
```bash
pip install ravenswood-toolkit
cd projects/my-client
ravenswood run
```

**Project-specific:**
- SQL transformations
- Config files
- Data files
- Custom connectors (optional)

---

## AI AGENTS: NEW CAPABILITY

### Current State
- No AI assistance
- Manual schema creation
- Manual data cleaning
- Manual SQL writing
- Manual field mapping

### Proposed State
```bash
# Auto-generate schemas
ravenswood ai schema --from data/sample.csv

# Auto-suggest cleaning
ravenswood ai clean --table staging.customers

# Auto-generate SQL
ravenswood ai transform --prompt "monthly revenue by segment"

# Auto-map fields
ravenswood ai map --source hubspot --target core.customers
```

**Implementation:**
- OpenAI API integration
- Claude API option
- Local model option (llama.cpp)
- Prompt templates
- Result validation

---

## MIGRATION IMPACT

### What Stays the Same
✓ All existing functionality works
✓ Existing connectors unchanged
✓ Pipeline logic unchanged
✓ Quality checks unchanged
✓ Database connections unchanged

### What Changes
→ File locations (src/ → toolkit/ravenswood/)
→ Import paths (from src.connectors → from ravenswood.connectors)
→ Config location (config/ → projects/demo/config/)
→ Can now install via pip
→ New CLI commands available

### Migration Effort
- File restructuring: 30 minutes (can be automated)
- Import path updates: 15 minutes (find/replace)
- AI agent skeleton: 2-3 hours (new feature)
- CLI implementation: 2-3 hours (new feature)
- Testing: 1-2 hours
- Documentation: 2-3 hours

**Total: 8-12 hours for complete migration**

---

## EXAMPLE USAGE: BEFORE vs AFTER

### BEFORE: Manual Setup

```bash
# Clone entire repo
git clone ravenswood_main
cd ravenswood_main

# Figure out what to copy
# ... manually copy src/, config/, scripts/
# ... manually install dependencies
# ... manually set up imports

# Configure
nano config/sources.yaml  # Manual editing

# Run
python scripts/run_pipeline.py  # Direct script execution

# Add new connector
# ... manually create connector file
# ... manually update imports
# ... manually test

# Total time: 2-4 hours for first setup
```

### AFTER: Automated Setup

```bash
# Install toolkit
pip install ravenswood-toolkit[postgres]

# Initialize project
ravenswood init client-bi
cd client-bi

# Configure (interactive)
ravenswood add-connector --type salesforce
# > Salesforce API key: ***
# ✓ Added

# Run
ravenswood run

# Add new connector (AI-assisted)
ravenswood ai connector --type custom-api --name internal_api
# > Base URL: https://api.internal.com
# ✓ Generated connector/internal_api.py
# ✓ Generated tests/test_internal_api.py

# Total time: 15-30 minutes for first setup
```

---

## COMPARISON SUMMARY

| Aspect | Current | Proposed | Benefit |
|--------|---------|----------|---------|
| **Deployment** | Manual copy | `pip install` | 90% faster setup |
| **Structure** | Mixed | Modular | Clear separation |
| **Versioning** | Monolithic | Independent | Easier updates |
| **AI Assistance** | None | Integrated | 10x faster dev |
| **Database Support** | Postgres only | Multi-DB | Vendor agnostic |
| **CLI** | None | Full CLI | Better UX |
| **Examples** | Scattered | Organized | Easier learning |
| **Setup Time** | 2-4 hours | 15-30 min | 80% reduction |

---

## NEXT ACTIONS

### Option A: Full Migration (Recommended)
```bash
# Execute complete restructuring
# - Move files to new structure
# - Create setup.py for pip install
# - Implement AI agent skeleton
# - Create CLI skeleton
# - Update documentation

# Timeline: 1-2 days
# Result: Production-ready deployable toolkit
```

### Option B: Partial Migration
```bash
# Just restructure files, no new features
# - Move src/ → toolkit/ravenswood/
# - Move pricing/ → pricing/ (separate)
# - Create projects/ folder
# - Basic setup.py

# Timeline: 2-4 hours
# Result: Better organization, no pip install yet
```

### Option C: Minimal Changes
```bash
# Keep current structure
# - Add AI agents to src/
# - Add CLI to src/
# - Keep everything else the same

# Timeline: 4-6 hours
# Result: New features, but still mixed structure
```

---

**Recommendation: Option A** - Full migration for maximum long-term benefit

The upfront investment (1-2 days) pays off in:
- Easy deployment for every future project
- Independent versioning and updates
- Professional packaging
- AI-accelerated development
- Clear separation of concerns

**Ready to proceed with Option A?**
