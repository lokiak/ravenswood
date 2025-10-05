# ADR-0001: Modular Repository Structure

**Date:** 2025-10-04
**Status:** Accepted
**Deciders:** Loki, Claude

## Context

The original Ravenswood repository mixed three distinct concerns in a monolithic structure:
1. Reusable BI toolkit (connectors, pipeline, quality)
2. Pricing calculator (separate business logic)
3. Project-specific implementations

This created several problems:
- Difficult to deploy just the toolkit
- Unclear separation of concerns
- Hard to version components independently
- Mixed project and framework code
- No clear deployment path for users

Users wanted to copy/deploy the BI toolkit to build tool-agnostic ETL pipelines.

## Decision

Restructure the repository into three independent modules:

1. **toolkit/** - Pip-installable BI development kit
   - Core package: `ravenswood`
   - Includes: connectors, pipeline, quality, AI agents, CLI
   - Installable: `pip install ravenswood-toolkit`

2. **pricing/** - Pip-installable pricing calculator
   - Independent package
   - Installable: `pip install ravenswood-pricing`

3. **projects/** - Project-specific implementations
   - Example projects
   - Client-specific configs
   - Not packaged

## Rationale

**Separation of Concerns:**
- Toolkit is reusable framework
- Pricing is business tool
- Projects are implementations
- Each can evolve independently

**Deployability:**
- Users can `pip install ravenswood-toolkit` and start immediately
- No manual file copying required
- Clear dependency management

**Versioning:**
- Toolkit can be v0.1.0 while pricing is v1.0.0
- Breaking changes in one don't affect the other
- Clearer changelog per module

**Professional Packaging:**
- Standard Python packaging (setup.py, pyproject.toml)
- Publishable to PyPI
- Proper dependency declaration

## Consequences

### Positive

- Easy deployment: `pip install` instead of manual copying
- Clear module boundaries
- Independent versioning
- Professional packaging
- Better documentation organization
- Easier to contribute to specific modules

### Negative

- Breaking change: import paths changed (`src.` → `ravenswood.`)
- Migration effort required (2 hours)
- More complex directory structure initially
- Need to maintain multiple setup.py files

### Neutral

- More directories, but better organized
- Documentation split across modules
- Separate changelogs per module

## Alternatives Considered

### Option A: Keep Monolithic Structure

**Pros:**
- No migration effort
- Simpler directory structure
- Single changelog

**Cons:**
- Continues existing problems
- Users still can't easily deploy
- No clear separation

**Why rejected:** Doesn't solve the core problem of deployability

### Option B: Separate Repositories

**Pros:**
- Complete independence
- Separate issues/PRs
- Clearest separation

**Cons:**
- Loss of shared context
- Harder to coordinate changes
- Duplicate infrastructure

**Why rejected:** Over-engineered for current needs, loses benefits of monorepo

### Option C: Git Submodules

**Pros:**
- Technical separation
- Independent git history

**Cons:**
- Complex workflow
- Confusing for contributors
- Deployment complexity

**Why rejected:** Adds complexity without significant benefit

## Implementation

Completed in phases:

1. **Phase 1:** Directory restructuring (30 min)
   - Created toolkit/, pricing/, projects/ directories
   - Moved src/ → toolkit/ravenswood/
   - Organized into modules

2. **Phase 2:** Import path updates (15 min)
   - Updated all imports from `src.` to `ravenswood.`
   - Verified no old imports remain

3. **Phase 3:** Package configuration (45 min)
   - Created setup.py for both modules
   - Created pyproject.toml
   - Added dependencies

4. **Phase 4:** Testing (30 min)
   - Verified imports work
   - Tested basic functionality

**Total Time:** ~2 hours

## Validation

Success criteria:

- [x] `pip install -e toolkit/` works
- [x] `from ravenswood import Pipeline` works
- [x] All import paths updated
- [x] Both modules independently installable
- [x] Documentation updated

## Related

- Implementation: docs/migration/option-a-full-migration.md
- Comparison: docs/migration/structure-comparison.md
- Original proposal: docs/migration/repo-structure-proposal.md

## Notes

This decision enabled the subsequent decision to add AI agents (ADR-0002) and CLI interface (ADR-0003), as the modular structure made it clear where these features belonged.
