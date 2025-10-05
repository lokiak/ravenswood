# Ravenswood Documentation

Complete documentation for Ravenswood BI Toolkit and Pricing Calculator.

---

## Quick Links

**New Here?**
- [Installation](getting-started/installation.md)
- [Quick Start - Toolkit](getting-started/quick-start-toolkit.md)
- [Quick Start - Pricing](getting-started/quick-start-pricing.md)

**Building ETL Pipelines?**
- [Deployment Guide](guides/deployment-guide.md)
- [Creating Connectors](guides/creating-connectors.md)
- [AI Agents Guide](guides/ai-agents-guide.md)

**API Reference?**
- [Toolkit API](api/toolkit/)
- [Pricing API](api/pricing/)

**Contributing?**
- [Development Setup](contributing/setup-dev-environment.md)
- [Code Style](contributing/code-style.md)
- [Testing](contributing/testing.md)

---

## Documentation Structure

### 📚 Getting Started

New user onboarding and tutorials.

- **Installation** - Installing toolkit and pricing modules
- **Quick Start - Toolkit** - Build your first ETL pipeline in 10 minutes
- **Quick Start - Pricing** - Price your first project in 5 minutes
- **First Project** - End-to-end tutorial

[Browse Getting Started →](getting-started/)

### 🏗️ Architecture

System design and technical architecture.

- **Overview** - High-level architecture of Ravenswood
- **Toolkit Architecture** - Connectors, pipeline, quality framework
- **Pricing Architecture** - Economics model, tiers, calculations
- **Data Flow** - How data moves through the system
- **Database Design** - Schema patterns and conventions

[Browse Architecture →](architecture/)

### 📖 Guides

Step-by-step how-to guides for specific tasks.

- **Deployment Guide** - Deploying toolkit to production
- **Creating Connectors** - Adding new data sources
- **AI Agents Guide** - Using AI to accelerate development
- **Quality Checks** - Configuring data quality validation
- **Custom Transformations** - Writing SQL transformations
- **Troubleshooting** - Common issues and solutions

[Browse Guides →](guides/)

### 🔌 API Reference

Technical reference for all modules (auto-generated from code).

- **Toolkit API** - Connectors, Pipeline, Quality, AI Agents
- **Pricing API** - Economics, Models, Tiers

[Browse API Reference →](api/)

### 👥 Contributing

Development guides for contributors.

- **Setup Dev Environment** - Setting up local development
- **Code Style** - Coding standards and conventions
- **Testing** - Writing and running tests
- **Pull Request Template** - How to submit PRs
- **Release Process** - How to cut releases
- **Handoff Checklist** - Project handoff procedures

[Browse Contributing →](contributing/)

### 🎯 Decisions

Architecture Decision Records (ADRs) - why we made key decisions.

- **0001: Modular Repo Structure** - Why we split toolkit/pricing
- **0002: AI Agent Framework** - Design choices for AI integration
- **0003: CLI Interface** - Command structure and design

[Browse Decisions →](decisions/)

### 📦 Migration

Historical documentation about repo evolution.

- **Option A: Full Migration** - Complete migration to modular structure
- **Structure Comparison** - Before/after comparison
- **Repo Structure Proposal** - Original proposal document
- **Import Path Changes** - Guide to updated imports

[Browse Migration Docs →](migration/)

### 📊 Case Studies

Real-world examples and lessons learned.

- **Chicago SMB** - Building BI platform for economic development
  - Executive summary
  - Realistic pricing analysis
  - Lessons learned

[Browse Case Studies →](case-studies/)

### 💰 Pricing

Pricing calculator documentation.

- **AI-Assisted Calibration** - Adjusting for AI-assisted development
- **Adjustments Summary** - Recent pricing calibration changes
- **Calculator Guide** - Using the pricing calculator
- **Freelance vs Firm** - Pricing models comparison

[Browse Pricing Docs →](pricing/)

### 📝 Changelog

Auto-generated changelogs tracking all changes.

- **Overall Changelog** - All changes across all modules
- **Toolkit Changelog** - Toolkit-specific changes
- **Pricing Changelog** - Pricing-specific changes

[Browse Changelogs →](changelog/)

---

## Documentation Automation

This documentation is partially automated:

- **Changelogs** - Auto-generated from git commits (using git-cliff)
- **API Reference** - Auto-generated from code docstrings (using pdoc3)
- **Feature Docs** - Auto-created when feature branches are created
- **ADRs** - Template-based with CLI helper

See [DOCUMENTATION_PLAN.md](../DOCUMENTATION_PLAN.md) for details.

---

## Finding What You Need

**"I want to..."**

| Goal | Documentation |
|------|---------------|
| Install Ravenswood | [Installation](getting-started/installation.md) |
| Build my first pipeline | [Quick Start - Toolkit](getting-started/quick-start-toolkit.md) |
| Price a project | [Quick Start - Pricing](getting-started/quick-start-pricing.md) |
| Add a new data source | [Creating Connectors](guides/creating-connectors.md) |
| Use AI to generate schemas | [AI Agents Guide](guides/ai-agents-guide.md) |
| Deploy to production | [Deployment Guide](guides/deployment-guide.md) |
| Understand the architecture | [Architecture Overview](architecture/overview.md) |
| Contribute code | [Contributing](contributing/) |
| See what changed | [Changelog](changelog/CHANGELOG.md) |

---

## Documentation Standards

All documentation follows these principles:

1. **User-Focused** - Written for users, not developers
2. **Example-Driven** - Show, don't just tell
3. **Always Current** - Auto-generated where possible
4. **Well-Organized** - Clear hierarchy and navigation
5. **Searchable** - Proper headings and keywords

### Writing Style

- Use active voice ("Run the command" not "The command should be run")
- Use present tense ("The system validates" not "The system will validate")
- Keep sentences short and clear
- Use code examples liberally
- Link to related documentation

### Formatting

- Use `code` for commands, filenames, and code
- Use **bold** for emphasis
- Use _italics_ sparingly
- Use > blockquotes for important notes
- Use lists for steps or options

---

## Feedback & Contributions

**Found an issue?**
- Open an issue on GitHub
- Submit a PR with fixes
- Ask in GitHub Discussions

**Want to improve docs?**
- All documentation is in Markdown
- Located in `docs/` folder
- Follow the style guide above
- Submit PRs welcome!

---

**Last Updated:** October 4, 2025
**Version:** 0.1.0
