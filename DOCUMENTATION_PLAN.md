# Documentation Organization & Automation Plan

**Date:** October 4, 2025
**Purpose:** Organize scattered docs and automate documentation capture

---

## CURRENT STATE (Scattered)

**Root Level Docs:**
- MIGRATION_COMPLETE.md
- REPO_STRUCTURE_PROPOSAL.md
- DEPLOYMENT_QUICKSTART.md
- STRUCTURE_COMPARISON.md
- ADJUSTMENTS_SUMMARY.md
- AI_ASSISTED_CALIBRATION.md
- CHICAGO_SMB_EXECUTIVE_SUMMARY.md
- CHICAGO_SMB_REALISTIC_PRICING.md
- README.md

**Existing docs/ folder:**
- ARCHITECTURE.md
- HANDOFF_CHECKLIST.md

**Module-specific:**
- pricing/README.md
- pricing/AI_ASSISTED_CALIBRATION.md
- pricing/CHICAGO_SMB_*.md
- toolkit/README.md

**Misplaced:**
- test_chicago_smb.py (at root, should be in pricing/)
- test_before_after.py (at root, should be in pricing/)

**Problems:**
- No clear categorization
- Duplicate/overlapping content
- Historical docs mixed with current docs
- No index or navigation
- Hard to find relevant information

---

## PROPOSED STRUCTURE

```
ravenswood_main/
│
├── README.md                           # Project overview, points to modules
│
├── docs/                               # Centralized documentation
│   │
│   ├── README.md                       # Documentation index
│   │
│   ├── getting-started/                # New user onboarding
│   │   ├── README.md
│   │   ├── installation.md
│   │   ├── quick-start-toolkit.md
│   │   ├── quick-start-pricing.md
│   │   └── first-project.md
│   │
│   ├── architecture/                   # System design
│   │   ├── README.md
│   │   ├── overview.md                 # ARCHITECTURE.md → here
│   │   ├── toolkit-architecture.md
│   │   ├── pricing-architecture.md
│   │   ├── data-flow.md
│   │   └── database-design.md
│   │
│   ├── guides/                         # How-to guides
│   │   ├── README.md
│   │   ├── creating-connectors.md
│   │   ├── ai-agents-guide.md
│   │   ├── deployment-guide.md         # DEPLOYMENT_QUICKSTART.md → here
│   │   ├── quality-checks.md
│   │   ├── custom-transformations.md
│   │   └── troubleshooting.md
│   │
│   ├── api/                            # API reference (auto-generated)
│   │   ├── README.md
│   │   ├── toolkit/
│   │   │   ├── connectors.md
│   │   │   ├── pipeline.md
│   │   │   ├── quality.md
│   │   │   └── ai-agents.md
│   │   └── pricing/
│   │       ├── economics.md
│   │       └── models.md
│   │
│   ├── contributing/                   # Development guides
│   │   ├── README.md
│   │   ├── setup-dev-environment.md
│   │   ├── code-style.md
│   │   ├── testing.md
│   │   ├── pull-request-template.md
│   │   └── release-process.md
│   │
│   ├── decisions/                      # Architecture Decision Records (ADRs)
│   │   ├── README.md
│   │   ├── 0001-modular-repo-structure.md
│   │   ├── 0002-ai-agent-framework.md
│   │   ├── 0003-cli-interface.md
│   │   └── template.md
│   │
│   ├── migration/                      # Migration & historical
│   │   ├── README.md
│   │   ├── option-a-full-migration.md  # MIGRATION_COMPLETE.md → here
│   │   ├── structure-comparison.md     # STRUCTURE_COMPARISON.md → here
│   │   ├── repo-structure-proposal.md  # REPO_STRUCTURE_PROPOSAL.md → here
│   │   └── import-path-changes.md
│   │
│   ├── case-studies/                   # Real-world examples
│   │   ├── README.md
│   │   ├── chicago-smb/
│   │   │   ├── overview.md             # CHICAGO_SMB_*.md → here
│   │   │   ├── realistic-pricing.md
│   │   │   └── lessons-learned.md
│   │   └── template-case-study.md
│   │
│   ├── pricing/                        # Pricing-specific docs
│   │   ├── README.md
│   │   ├── ai-assisted-calibration.md  # AI_ASSISTED_CALIBRATION.md → here
│   │   ├── adjustments-summary.md      # ADJUSTMENTS_SUMMARY.md → here
│   │   ├── calculator-guide.md
│   │   └── freelance-vs-firm.md
│   │
│   └── changelog/                      # Auto-generated changelogs
│       ├── CHANGELOG.md                # Overall changelog
│       ├── toolkit-CHANGELOG.md
│       └── pricing-CHANGELOG.md
│
├── toolkit/
│   ├── README.md                       # Module overview
│   └── docs/                           # Module-specific detailed docs
│       ├── connectors/
│       ├── ai-agents/
│       └── examples/
│
├── pricing/
│   ├── README.md                       # Module overview
│   └── docs/                           # Module-specific detailed docs
│       └── examples/
│
└── projects/
    └── ravenswood_demo/
        └── README.md                   # Project-specific docs
```

---

## DOCUMENTATION CATEGORIES

### 1. Getting Started (NEW)
**Audience:** New users
**Purpose:** Quick onboarding

Files to create:
- `installation.md` - How to install toolkit/pricing
- `quick-start-toolkit.md` - Build first ETL pipeline in 10 min
- `quick-start-pricing.md` - Price first project in 5 min
- `first-project.md` - End-to-end tutorial

### 2. Architecture
**Audience:** Developers, contributors
**Purpose:** Understand system design

Move existing:
- `docs/ARCHITECTURE.md` → `docs/architecture/overview.md`

Create new:
- `toolkit-architecture.md` - Connectors, pipeline, quality
- `pricing-architecture.md` - Economics, models, tiers
- `data-flow.md` - How data flows through system
- `database-design.md` - Schema design patterns

### 3. Guides
**Audience:** Users doing specific tasks
**Purpose:** Step-by-step instructions

Move existing:
- `DEPLOYMENT_QUICKSTART.md` → `docs/guides/deployment-guide.md`

Create new:
- `creating-connectors.md` - How to add new data sources
- `ai-agents-guide.md` - Using AI agents effectively
- `quality-checks.md` - Configuring data quality
- `custom-transformations.md` - Writing SQL transformations
- `troubleshooting.md` - Common issues and solutions

### 4. API Reference (AUTO-GENERATED)
**Audience:** Developers
**Purpose:** Technical reference

Auto-generate from code:
- Extract docstrings → Markdown
- Tool: Sphinx, pdoc3, or mkdocstrings

### 5. ADRs (Architecture Decision Records)
**Audience:** Future developers
**Purpose:** Document why decisions were made

Create for major decisions:
- `0001-modular-repo-structure.md` - Why we split into toolkit/pricing
- `0002-ai-agent-framework.md` - Why OpenAI, design choices
- `0003-cli-interface.md` - Why Click, command structure

### 6. Migration Docs
**Audience:** Historical reference
**Purpose:** Track evolution

Move existing:
- `MIGRATION_COMPLETE.md` → `docs/migration/option-a-full-migration.md`
- `STRUCTURE_COMPARISON.md` → `docs/migration/structure-comparison.md`
- `REPO_STRUCTURE_PROPOSAL.md` → `docs/migration/repo-structure-proposal.md`

### 7. Case Studies
**Audience:** Sales, examples
**Purpose:** Show real-world usage

Move existing:
- `CHICAGO_SMB_*.md` → `docs/case-studies/chicago-smb/`

### 8. Pricing Docs
**Audience:** Consultants using pricing tool
**Purpose:** Pricing calculator usage

Move existing:
- `AI_ASSISTED_CALIBRATION.md` → `docs/pricing/ai-assisted-calibration.md`
- `ADJUSTMENTS_SUMMARY.md` → `docs/pricing/adjustments-summary.md`

---

## AUTOMATION STRATEGY

### Phase 1: Basic Automation (Immediate)

#### 1.1 Changelog Auto-Generation

**Tool:** conventional-changelog or git-cliff

**Setup:**
```bash
# Install git-cliff
brew install git-cliff  # or cargo install git-cliff

# Create config
cat > cliff.toml <<EOF
[changelog]
header = "# Changelog"
body = """
{% for group, commits in commits | group_by(attribute="group") %}
    ### {{ group | upper_first }}
    {% for commit in commits %}
        - {{ commit.message | upper_first }}
    {% endfor %}
{% endfor %}
"""

[git]
conventional_commits = true
filter_unconventional = true
commit_parsers = [
    { message = "^feat", group = "Features"},
    { message = "^fix", group = "Bug Fixes"},
    { message = "^doc", group = "Documentation"},
    { message = "^perf", group = "Performance"},
    { message = "^refactor", group = "Refactoring"},
    { message = "^style", group = "Styling"},
    { message = "^test", group = "Testing"},
    { message = "^chore", group = "Miscellaneous"},
]
EOF

# Generate changelog
git cliff -o docs/changelog/CHANGELOG.md
```

**Commit Convention:**
```
feat(toolkit): add Google Sheets connector
fix(pricing): correct revision multiplier calculation
docs(guides): add AI agents usage guide
refactor(pipeline): split extract into separate module
test(connectors): add HubSpot connector tests
```

#### 1.2 Git Hooks for Documentation

**Pre-commit Hook:**
```bash
# .git/hooks/pre-commit
#!/bin/bash

# Check for TODO/FIXME without corresponding issue
if git diff --cached | grep -E '(TODO|FIXME)'; then
    echo "Warning: Code contains TODO/FIXME comments"
    echo "Consider creating a GitHub issue"
fi

# Check for new functions without docstrings
if git diff --cached --name-only | grep -E '\.py$'; then
    echo "Checking for missing docstrings..."
    python scripts/check_docstrings.py
fi

# Update changelog on new commits
if [ -f cliff.toml ]; then
    git cliff -o docs/changelog/CHANGELOG.md
    git add docs/changelog/CHANGELOG.md
fi
```

**Pre-push Hook:**
```bash
# .git/hooks/pre-push
#!/bin/bash

# Ensure API docs are up to date
echo "Regenerating API documentation..."
python scripts/generate_api_docs.py

# Check if docs changed
if ! git diff --quiet docs/api/; then
    echo "ERROR: API docs are out of sync!"
    echo "Run: python scripts/generate_api_docs.py"
    echo "Then commit the changes"
    exit 1
fi
```

#### 1.3 Auto-Generate API Docs

**Script: `scripts/generate_api_docs.py`**
```python
"""
Auto-generate API documentation from docstrings.
Uses pdoc3 or mkdocstrings.
"""

import subprocess
from pathlib import Path

# Generate for toolkit
subprocess.run([
    "pdoc3",
    "--html",
    "--output-dir", "docs/api/toolkit",
    "--force",
    "ravenswood"
])

# Generate for pricing
subprocess.run([
    "pdoc3",
    "--html",
    "--output-dir", "docs/api/pricing",
    "--force",
    "pricing"
])

print("✓ API documentation generated")
```

### Phase 2: Advanced Automation (Next Week)

#### 2.1 Feature Documentation Template

**Template:** `docs/.templates/feature.md`
```markdown
# Feature: [Feature Name]

**Status:** [Proposed|In Progress|Completed]
**Created:** YYYY-MM-DD
**Author:** [Name]

## Overview

[Brief description of the feature]

## Motivation

Why are we building this?

## Design

### Architecture
[How it fits into the system]

### API
```python
# Example usage
```

### Configuration
```yaml
# Config changes
```

## Implementation

- [ ] Task 1
- [ ] Task 2
- [ ] Tests
- [ ] Documentation

## Testing

How to test this feature.

## Migration

Impact on existing users.

## Rollout

How to release this feature.
```

**Auto-create on feature branch:**
```bash
# Git hook: post-checkout
#!/bin/bash

# If new branch starts with "feature/"
if [[ $3 == 1 ]] && [[ $(git rev-parse --abbrev-ref HEAD) == feature/* ]]; then
    FEATURE_NAME=$(git rev-parse --abbrev-ref HEAD | sed 's/feature\///')
    DOC_FILE="docs/features/${FEATURE_NAME}.md"

    if [ ! -f "$DOC_FILE" ]; then
        cp docs/.templates/feature.md "$DOC_FILE"
        sed -i '' "s/\[Feature Name\]/${FEATURE_NAME}/" "$DOC_FILE"
        sed -i '' "s/YYYY-MM-DD/$(date +%Y-%m-%d)/" "$DOC_FILE"
        echo "Created feature documentation: $DOC_FILE"
    fi
fi
```

#### 2.2 ADR (Architecture Decision Record) Template

**Template:** `docs/decisions/template.md`
```markdown
# ADR-XXXX: [Title]

**Date:** YYYY-MM-DD
**Status:** [Proposed|Accepted|Deprecated|Superseded]
**Deciders:** [Names]

## Context

What is the issue we're trying to solve?

## Decision

What did we decide?

## Rationale

Why did we make this decision?

## Consequences

### Positive
- What improves

### Negative
- What gets worse

### Neutral
- What changes but is neither good nor bad

## Alternatives Considered

1. **Option A**
   - Pros: ...
   - Cons: ...

2. **Option B**
   - Pros: ...
   - Cons: ...

## Implementation

How to implement this decision.

## Related

- Links to related ADRs
- Links to PRs implementing this
```

**CLI to create ADR:**
```bash
# scripts/create_adr.sh
#!/bin/bash

TITLE=$1
NEXT_NUM=$(ls -1 docs/decisions/[0-9]*.md 2>/dev/null | wc -l | tr -d ' ')
NEXT_NUM=$((NEXT_NUM + 1))
FILENAME=$(printf "docs/decisions/%04d-%s.md" $NEXT_NUM "${TITLE// /-}" | tr '[:upper:]' '[:lower:]')

cp docs/decisions/template.md "$FILENAME"
sed -i '' "s/ADR-XXXX/ADR-$(printf "%04d" $NEXT_NUM)/" "$FILENAME"
sed -i '' "s/\[Title\]/$TITLE/" "$FILENAME"
sed -i '' "s/YYYY-MM-DD/$(date +%Y-%m-%d)/" "$FILENAME"

echo "Created: $FILENAME"
$EDITOR "$FILENAME"
```

#### 2.3 Code Comment Extraction

**Extract inline docs to markdown:**
```python
# scripts/extract_todos.py
"""
Extract TODO/FIXME comments and generate issues list.
"""

import re
from pathlib import Path

TODO_PATTERN = r'#\s*(TODO|FIXME):\s*(.+)'

todos = []

for py_file in Path('toolkit/ravenswood').rglob('*.py'):
    with open(py_file) as f:
        for i, line in enumerate(f, 1):
            match = re.search(TODO_PATTERN, line)
            if match:
                todos.append({
                    'file': str(py_file),
                    'line': i,
                    'type': match.group(1),
                    'message': match.group(2)
                })

# Generate markdown
with open('docs/contributing/TODO.md', 'w') as f:
    f.write('# TODO List\n\n')
    f.write('Auto-generated from code comments.\n\n')

    for todo in todos:
        f.write(f"- [ ] **{todo['type']}** ({todo['file']}:{todo['line']}): {todo['message']}\n")

print(f"✓ Generated TODO list with {len(todos)} items")
```

#### 2.4 Session Capture

**Record development sessions:**
```bash
# scripts/dev_session.sh
#!/bin/bash

SESSION_NAME="dev-$(date +%Y%m%d-%H%M)"
LOG_FILE="docs/.sessions/${SESSION_NAME}.md"

mkdir -p docs/.sessions

cat > "$LOG_FILE" <<EOF
# Development Session: $(date +"%Y-%m-%d %H:%M")

## Session Goals
[What are you working on?]

## Changes Made
$(git status --short)

## Commands Run
EOF

# Start session logging
script -a "$LOG_FILE"

# On exit, append summary
trap "echo '\n## Session Summary\n' >> $LOG_FILE" EXIT
```

### Phase 3: CI/CD Automation (Future)

#### 3.1 GitHub Actions Workflow

**`.github/workflows/docs.yml`:**
```yaml
name: Documentation

on:
  push:
    branches: [main]
  pull_request:

jobs:
  generate-docs:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Setup Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: |
          pip install pdoc3 mkdocs mkdocs-material
          pip install -e toolkit/

      - name: Generate API docs
        run: python scripts/generate_api_docs.py

      - name: Build docs site
        run: mkdocs build

      - name: Deploy to GitHub Pages
        if: github.ref == 'refs/heads/main'
        uses: peaceiris/actions-gh-pages@v3
        with:
          github_token: ${{ secrets.GITHUB_TOKEN }}
          publish_dir: ./site
```

#### 3.2 Documentation Coverage Check

**Check if new code has docs:**
```python
# scripts/check_doc_coverage.py
"""
Check documentation coverage for new code.
"""

import ast
from pathlib import Path

def has_docstring(node):
    return (ast.get_docstring(node) is not None)

def check_file(filepath):
    with open(filepath) as f:
        tree = ast.parse(f.read())

    issues = []

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            if not has_docstring(node):
                issues.append(f"{filepath}:{node.lineno} - {node.name} missing docstring")

    return issues

# Run on changed files
changed_files = [...]  # Get from git diff
all_issues = []

for file in changed_files:
    all_issues.extend(check_file(file))

if all_issues:
    print("Documentation coverage issues:")
    for issue in all_issues:
        print(f"  - {issue}")
    exit(1)
```

---

## DOCUMENTATION WORKFLOW

### For New Features

1. **Create feature branch**
   ```bash
   git checkout -b feature/google-sheets-connector
   # Auto-generates docs/features/google-sheets-connector.md
   ```

2. **Fill in feature doc as you develop**
   - Update design section
   - Add code examples
   - Document configuration

3. **Write code with docstrings**
   ```python
   def extract_sheet_data(spreadsheet_id: str, range: str) -> pd.DataFrame:
       """
       Extract data from Google Sheets.

       Args:
           spreadsheet_id: Google Sheets ID
           range: A1 notation range (e.g., 'Sheet1!A1:D10')

       Returns:
           DataFrame with sheet data

       Example:
           >>> df = extract_sheet_data('abc123', 'Sheet1!A1:D10')
           >>> print(df.head())
       """
   ```

4. **Commit with conventional format**
   ```bash
   git commit -m "feat(connectors): add Google Sheets connector

   - Implements OAuth2 authentication
   - Supports multiple sheets
   - Handles range notation

   Closes #42"
   ```

5. **Pre-commit hook auto-updates changelog**

6. **Push triggers CI**
   - Generates API docs
   - Checks doc coverage
   - Deploys to docs site

### For Bug Fixes

1. **Create fix branch**
   ```bash
   git checkout -b fix/hubspot-rate-limiting
   ```

2. **Fix bug, add test, update docs if needed**

3. **Commit**
   ```bash
   git commit -m "fix(connectors): handle HubSpot rate limiting

   - Add exponential backoff
   - Respect X-Rate-Limit headers
   - Add retry configuration

   Fixes #55"
   ```

4. **Changelog auto-updated**

### For Major Decisions

1. **Create ADR**
   ```bash
   ./scripts/create_adr.sh "Use SQLAlchemy for database abstraction"
   ```

2. **Fill in ADR template**
   - Context
   - Decision
   - Alternatives considered
   - Consequences

3. **Commit ADR with code**
   ```bash
   git add docs/decisions/0004-sqlalchemy-abstraction.md
   git commit -m "docs(adr): add ADR for SQLAlchemy abstraction"
   ```

---

## IMMEDIATE ACTION PLAN

### Week 1: Organize Existing Docs

- [ ] Create new docs/ structure
- [ ] Move all scattered docs to proper locations
- [ ] Create README.md index in docs/
- [ ] Archive historical docs in docs/migration/
- [ ] Update root README.md to point to docs/

### Week 2: Basic Automation

- [ ] Install git-cliff for changelogs
- [ ] Set up pre-commit hooks
- [ ] Create feature/ADR templates
- [ ] Write generate_api_docs.py script
- [ ] Set up mkdocs for docs site

### Week 3: Advanced Automation

- [ ] Create documentation workflows in GitHub Actions
- [ ] Set up automatic API doc generation on push
- [ ] Add doc coverage checks to CI
- [ ] Create contribution guidelines with doc requirements

---

## TOOLS & DEPENDENCIES

**Documentation Generation:**
- `mkdocs` - Static site generator
- `mkdocs-material` - Material theme
- `pdoc3` or `mkdocstrings` - API doc generation
- `git-cliff` - Changelog generation

**Quality Checks:**
- `pydocstyle` - Docstring style checking
- `interrogate` - Docstring coverage measurement

**Git Automation:**
- Git hooks (pre-commit, pre-push, post-checkout)
- GitHub Actions

**Install:**
```bash
pip install mkdocs mkdocs-material mkdocstrings pdoc3 pydocstyle interrogate
brew install git-cliff  # or cargo install git-cliff
```

---

## SUCCESS METRICS

**Well-Documented = **
- ✓ Every public function has docstring
- ✓ Every module has README
- ✓ Every major decision has ADR
- ✓ Every feature has guide
- ✓ Changelog auto-updated on every commit
- ✓ API docs always in sync with code
- ✓ New contributors can onboard in <1 hour

**Automation Working = **
- ✓ Docs update without manual intervention
- ✓ Pre-commit catches missing docs
- ✓ CI fails if doc coverage decreases
- ✓ Changelogs accurate and comprehensive
- ✓ No stale documentation

---

Ready to execute? I can start by reorganizing the existing docs.
