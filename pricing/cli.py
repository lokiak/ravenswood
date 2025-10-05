"""
Command-line interface for pricing system.
"""

import click
from pricing.core.economics import EconomicsCalculator
from pricing.core.project import ProjectPricingEngine
from pricing.core.retainer import RetainerPricingEngine
from pricing.core.product import ProductPricingEngine
from pricing.core.decision import DecisionEngine
from pricing.models import ProjectInputs, RetainerInputs, DecisionInputs


@click.group()
def cli():
    """Ravenswood Pricing Calculator CLI"""
    pass


@cli.command()
def economics():
    """Show hourly rate calculations."""
    calc = EconomicsCalculator()
    rates = calc.get_hourly_rates()

    click.echo("\n=== ECONOMICS ===")
    click.echo(f"Billable hours/year: {rates['billable_hours_per_year']:.0f}")
    click.echo(f"Base hourly floor:   ${rates['base_floor']:.2f}")
    click.echo(f"Premium hourly:      ${rates['premium']:.2f}")
    click.echo(f"Illustrative high:   ${rates['illustrative_high']:.2f}")


@cli.command()
@click.option('--sources', default=3, help='Number of data sources')
@click.option('--integrations', default=2, help='Number of integrations')
@click.option('--pipelines', default=2, help='Number of pipelines')
@click.option('--dashboards', default=2, help='Number of dashboards')
@click.option('--rush', is_flag=True, help='Apply rush pricing')
@click.option('--complexity', default=1.0, help='Complexity multiplier')
def project(sources, integrations, pipelines, dashboards, rush, complexity):
    """Calculate project pricing."""

    engine = ProjectPricingEngine()

    inputs = ProjectInputs(
        discovery_days=2,
        build_days=10,
        qa_days=3,
        integrations_count=integrations,
        data_sources_count=sources,
        pipelines_count=pipelines,
        dashboards_count=dashboards,
        rush=rush,
        complexity_multiplier=complexity
    )

    result = engine.calculate(inputs)

    click.echo("\n=== PROJECT PRICING ===")
    click.echo(f"Total Days:  {result.total_days:.1f}")
    click.echo(f"Total Hours: {result.total_hours:.0f}")
    click.echo(f"\n3-Tier Pricing:")
    click.echo(f"  Essential: ${result.tier_essential:,.0f}")
    click.echo(f"  Pro:       ${result.tier_pro:,.0f}")
    click.echo(f"  Elite:     ${result.tier_elite:,.0f}")
    click.echo(f"\nValue Anchors: ${result.value_anchor_low:,.0f} - ${result.value_anchor_high:,.0f}")
    click.echo(f"Margin: {result.margin_pct:.1f}%")

    if not result.within_value_range:
        click.echo(click.style("\n⚠️  Warning: Price exceeds value anchor", fg='yellow'))


@cli.command()
@click.option('--hours', default=27, help='Total monthly hours')
def retainer(hours):
    """Calculate retainer pricing."""

    engine = RetainerPricingEngine()
    inputs = RetainerInputs()
    result = engine.calculate(inputs)

    click.echo("\n=== RETAINER PRICING ===")
    click.echo(f"Monthly Hours: {result.total_monthly_hours:.0f}")
    click.echo(f"\n3-Tier Pricing:")
    click.echo(f"  Bronze: ${result.bronze_monthly:,.0f}/mo")
    click.echo(f"  Silver: ${result.silver_monthly:,.0f}/mo")
    click.echo(f"  Gold:   ${result.gold_monthly:,.0f}/mo")
    click.echo(f"\nSetup Fee: ${result.setup_fee:,.0f}")
    click.echo(f"Overage Rate: ${result.overage_rate:.2f}/hr")


@cli.command()
@click.argument('product_name')
def product(product_name):
    """Calculate productized pricing."""

    engine = ProductPricingEngine()

    try:
        inputs = engine.get_product_by_name(product_name)
    except ValueError as e:
        click.echo(click.style(f"Error: {e}", fg='red'))
        return

    result = engine.calculate(inputs)

    click.echo(f"\n=== PRODUCT: {inputs.product_name} ===")
    click.echo(f"One-time Setup: ${result.suggested_one_time_price:,.0f}")
    click.echo(f"Annual Support: ${result.suggested_annual_support_price:,.0f}/year")
    click.echo(f"Year 1 Total:   ${result.total_year_one_price:,.0f}")
    click.echo(f"Margin:         {result.margin_pct:.1f}%")


@cli.command()
@click.option('--monthly-hours', default=20, help='Expected monthly hours')
@click.option('--sources', default=3, help='Number of data sources')
@click.option('--recurring', is_flag=True, help='Recurring engagement')
def decide(monthly_hours, sources, recurring):
    """Get model recommendation."""

    engine = DecisionEngine()

    inputs = DecisionInputs(
        monthly_hours=monthly_hours,
        data_sources=sources,
        recurring=recurring
    )

    result = engine.recommend(inputs)

    click.echo(f"\n=== RECOMMENDATION: {result.recommended_model.upper()} ===")
    click.echo(f"Confidence: {result.confidence:.0%}")
    click.echo("\nReasoning:")
    for reason in result.reasoning:
        click.echo(f"  • {reason}")
    click.echo("\nNext Steps:")
    for step in result.next_steps:
        click.echo(f"  → {step}")

    if result.alternative_models:
        click.echo(f"\nAlternatives: {', '.join(result.alternative_models)}")


if __name__ == '__main__':
    cli()
