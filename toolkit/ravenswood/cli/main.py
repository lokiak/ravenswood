"""
Ravenswood CLI - Main entry point.

Commands:
  init         Initialize new project
  run          Run full pipeline
  extract      Extract data from sources
  load         Load data to database
  transform    Run SQL transformations
  quality      Run quality checks
  ai           AI agent commands
  add-connector Add new data source
"""

import click
from pathlib import Path

from ravenswood import __version__


@click.group()
@click.version_option(version=__version__)
def cli():
    """Ravenswood BI Toolkit - Tool-agnostic ETL pipelines with AI assistance"""
    pass


@cli.command()
@click.argument('project_name')
@click.option('--template', is_flag=True, help='Create as template project')
@click.option('--path', type=click.Path(), help='Custom path for project')
def init(project_name: str, template: bool, path: str):
    """Initialize a new Ravenswood project"""
    from ravenswood.cli.init_project import initialize_project

    target_path = Path(path) if path else Path.cwd() / project_name
    click.echo(f"Initializing project: {project_name}")
    click.echo(f"Location: {target_path}")

    initialize_project(project_name, target_path, is_template=template)

    click.echo(f"\n✓ Project created successfully!")
    click.echo(f"\nNext steps:")
    click.echo(f"  cd {project_name}")
    click.echo(f"  ravenswood add-connector")
    click.echo(f"  ravenswood run")


@cli.command()
@click.option('--lookback-days', type=int, help='Days to look back for data extraction')
@click.option('--demo', is_flag=True, help='Run in demo mode with sample data')
def run(lookback_days: int, demo: bool):
    """Run full pipeline (extract → transform → load → quality)"""
    from ravenswood.pipeline import Pipeline

    click.echo("Starting pipeline...")

    if demo:
        click.echo("Running in DEMO mode with sample data")

    pipeline = Pipeline(lookback_days=lookback_days)
    result = pipeline.run()

    if result['status'] == 'success':
        click.echo(f"\n✓ Pipeline completed in {result['duration_seconds']:.1f}s")
    else:
        click.echo(f"\n✗ Pipeline failed: {result.get('error')}", err=True)
        raise click.Abort()


@cli.command()
@click.option('--lookback-days', type=int, help='Days to look back')
def extract(lookback_days: int):
    """Extract data from configured sources"""
    from ravenswood.pipeline import Pipeline

    click.echo("Extracting data...")

    pipeline = Pipeline(lookback_days=lookback_days)
    result = pipeline.extract()

    click.echo(f"✓ Extracted {result['total_records']:,} records from {result['sources_succeeded']} sources")


@cli.command()
def load():
    """Load extracted data to database"""
    from ravenswood.pipeline import Pipeline

    click.echo("Loading data...")

    pipeline = Pipeline()
    # Note: This would need extract result - simplified for now
    result = pipeline.stage({})

    click.echo(f"✓ Loaded {result['total_rows']:,} rows to {result['tables_loaded']} tables")


@cli.command()
def transform():
    """Run SQL transformations (stg → core → marts)"""
    from ravenswood.pipeline import Pipeline

    click.echo("Running transformations...")

    pipeline = Pipeline()
    result = pipeline.transform()

    click.echo(f"✓ Ran {result['models_run']} models ({result['models_failed']} failed)")


@cli.command()
@click.option('--report', type=click.Choice(['text', 'html', 'json']), default='text',
              help='Output format')
@click.option('--output', type=click.Path(), help='Output file path')
def quality(report: str, output: str):
    """Run data quality checks"""
    from ravenswood.pipeline import Pipeline

    click.echo("Running quality checks...")

    pipeline = Pipeline()
    result = pipeline.quality_checks()

    click.echo(f"\n✓ Checks: {result['checks_passed']}/{result['checks_run']} passed ({result['pass_rate_pct']}%)")

    if result['critical_failures']:
        click.echo(f"\nWARNING: {len(result['critical_failures'])} Tier-0 failures", err=True)


@cli.command()
@click.option('--type', 'connector_type',
              type=click.Choice(['hubspot', 'stripe', 'salesforce', 'google-sheets', 'csv', 'custom']),
              prompt='Which connector?',
              help='Connector type')
@click.option('--name', help='Connector name (for custom connectors)')
@click.option('--interactive', is_flag=True, default=True, help='Interactive setup')
def add_connector(connector_type: str, name: str, interactive: bool):
    """Add a new data source connector"""
    from ravenswood.cli.add_connector import add_connector_to_config

    click.echo(f"\nAdding {connector_type} connector...")

    add_connector_to_config(connector_type, name, interactive=interactive)

    click.echo(f"✓ Added {connector_type} connector to config/sources.yaml")
    click.echo(f"\nNext step: ravenswood run")


@cli.group()
def ai():
    """AI agent commands"""
    pass


@ai.command('schema')
@click.option('--from', 'source_file', type=click.Path(exists=True), required=True,
              help='Source file to analyze (CSV, JSON)')
@click.option('--output', type=click.Path(), help='Output SQL file path')
@click.option('--api-key', envvar='OPENAI_API_KEY', help='OpenAI API key')
def ai_schema(source_file: str, output: str, api_key: str):
    """Generate schema from sample data using AI"""
    from ravenswood.cli.ai_assist import generate_schema

    if not api_key:
        click.echo("Error: OPENAI_API_KEY not set", err=True)
        raise click.Abort()

    click.echo(f"Analyzing {source_file}...")

    generate_schema(source_file, output, api_key)

    click.echo(f"✓ Generated schema")
    if output:
        click.echo(f"✓ Saved to {output}")


@ai.command('clean')
@click.option('--file', type=click.Path(exists=True), help='File to analyze')
@click.option('--table', help='Database table to analyze')
@click.option('--api-key', envvar='OPENAI_API_KEY', help='OpenAI API key')
@click.option('--apply', is_flag=True, help='Apply fixes automatically')
def ai_clean(file: str, table: str, api_key: str, apply: bool):
    """Analyze and fix data quality issues using AI"""
    from ravenswood.cli.ai_assist import clean_data

    if not file and not table:
        click.echo("Error: Specify --file or --table", err=True)
        raise click.Abort()

    if not api_key:
        click.echo("Error: OPENAI_API_KEY not set", err=True)
        raise click.Abort()

    click.echo(f"Analyzing data quality...")

    clean_data(file or table, api_key, apply_fixes=apply)


@ai.command('sql')
@click.option('--prompt', required=True, help='Natural language description')
@click.option('--output', type=click.Path(), help='Output SQL file')
@click.option('--api-key', envvar='OPENAI_API_KEY', help='OpenAI API key')
def ai_sql(prompt: str, output: str, api_key: str):
    """Generate SQL from natural language using AI"""
    from ravenswood.cli.ai_assist import generate_sql

    if not api_key:
        click.echo("Error: OPENAI_API_KEY not set", err=True)
        raise click.Abort()

    click.echo(f"Generating SQL...")

    sql = generate_sql(prompt, api_key)

    click.echo(f"\n{sql}\n")

    if output:
        Path(output).write_text(sql)
        click.echo(f"✓ Saved to {output}")


@ai.command('map')
@click.option('--source', required=True, help='Source table/schema')
@click.option('--target', required=True, help='Target table/schema')
@click.option('--output', type=click.Path(), help='Output SQL file')
@click.option('--api-key', envvar='OPENAI_API_KEY', help='OpenAI API key')
def ai_map(source: str, target: str, output: str, api_key: str):
    """Suggest field mappings between schemas using AI"""
    from ravenswood.cli.ai_assist import suggest_mappings

    if not api_key:
        click.echo("Error: OPENAI_API_KEY not set", err=True)
        raise click.Abort()

    click.echo(f"Analyzing schemas...")

    suggest_mappings(source, target, output, api_key)

    click.echo(f"✓ Generated field mappings")


if __name__ == '__main__':
    cli()
