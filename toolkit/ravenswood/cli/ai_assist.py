"""
AI assistance CLI commands.
Wrappers around AI agent functionality for CLI usage.
"""

import click
from pathlib import Path
from typing import Optional


def generate_schema(source_file: str, output: Optional[str], api_key: str):
    """
    Generate database schema from sample data file.

    Args:
        source_file: Path to source data file (CSV, JSON)
        output: Optional output path for SQL file
        api_key: OpenAI API key
    """
    from ravenswood.ai_agents.schema_generator import SchemaGenerator

    generator = SchemaGenerator(api_key=api_key)

    # Analyze file
    schema = generator.analyze_file(source_file)

    # Print schema
    click.echo("\nGenerated Schema:")
    click.echo("=" * 60)
    click.echo(schema['sql'])
    click.echo("=" * 60)

    click.echo(f"\nDetected {len(schema['columns'])} columns")
    click.echo(f"Suggested {len(schema['quality_checks'])} quality checks")

    # Save if output specified
    if output:
        Path(output).parent.mkdir(parents=True, exist_ok=True)
        Path(output).write_text(schema['sql'])


def clean_data(source: str, api_key: str, apply_fixes: bool = False):
    """
    Analyze and optionally fix data quality issues.

    Args:
        source: Path to file or table name
        api_key: OpenAI API key
        apply_fixes: Whether to apply fixes automatically
    """
    from ravenswood.ai_agents.cleaner_agent import CleanerAgent

    cleaner = CleanerAgent(api_key=api_key)

    # Analyze
    if Path(source).exists():
        issues = cleaner.analyze_file(source)
    else:
        issues = cleaner.analyze_table(source)

    # Display issues
    click.echo(f"\nFound {len(issues)} issues:\n")

    for i, issue in enumerate(issues, 1):
        click.echo(f"{i}. {issue['column']}: {issue['issue']} ({issue['affected_rows']} rows)")
        click.echo(f"   Examples: {', '.join(map(str, issue['examples'][:3]))}")
        click.echo(f"   Suggested fix: {issue['suggested_fix'][:100]}...")
        click.echo()

    # Apply fixes if requested
    if apply_fixes or click.confirm("\nApply fixes?"):
        click.echo("Applying fixes...")

        for issue in issues:
            if issue['auto_fixable']:
                cleaner.apply_fix(issue)
                click.echo(f"✓ Fixed {issue['column']}")
            else:
                click.echo(f"⊗ Skipped {issue['column']} (manual review needed)")


def generate_sql(prompt: str, api_key: str) -> str:
    """
    Generate SQL from natural language description.

    Args:
        prompt: Natural language description
        api_key: OpenAI API key

    Returns:
        Generated SQL
    """
    from ravenswood.ai_agents.sql_generator import SQLGenerator

    generator = SQLGenerator(api_key=api_key)

    sql = generator.generate(
        prompt=prompt,
        database_type='postgres'
    )

    return sql


def suggest_mappings(source: str, target: str, output: Optional[str], api_key: str):
    """
    Suggest field mappings between two schemas.

    Args:
        source: Source table/schema name
        target: Target table/schema name
        output: Optional output path for mapping SQL
        api_key: OpenAI API key
    """
    from ravenswood.ai_agents.mapping_assistant import MappingAssistant

    assistant = MappingAssistant(api_key=api_key)

    # Get schemas (from database or config)
    # For now, simplified version
    mappings = assistant.suggest_mappings(source, target)

    # Display mappings
    click.echo(f"\nSuggested mappings from {source} → {target}:\n")

    for i, mapping in enumerate(mappings, 1):
        click.echo(f"{i}. {mapping['source_field']} → {mapping['target_field']}")
        click.echo(f"   Transform: {mapping['transform']}")
        click.echo(f"   Confidence: {mapping['confidence']:.0%}")
        click.echo()

    # Generate SQL if output specified
    if output:
        sql = assistant.generate_mapping_sql(mappings, source, target)
        Path(output).parent.mkdir(parents=True, exist_ok=True)
        Path(output).write_text(sql)
        click.echo(f"✓ Saved mapping SQL to {output}")
