"""
Sample quote generation examples.

Demonstrates how to use the pricing system programmatically
to generate quotes for different client scenarios.
"""

import sys
sys.path.insert(0, '/Users/loki/Downloads/ravenswood_main')

from pricing.core.project import ProjectPricingEngine
from pricing.core.retainer import RetainerPricingEngine
from pricing.core.product import ProductPricingEngine
from pricing.core.decision import DecisionEngine
from pricing.models import ProjectInputs, RetainerInputs, DecisionInputs


def example_1_simple_dashboard_project():
    """Example 1: Simple dashboard project for SMB client."""

    print("\n" + "="*60)
    print("EXAMPLE 1: Simple Dashboard Project")
    print("="*60)

    # Step 1: Get recommendation
    decision_engine = DecisionEngine()
    recommendation = decision_engine.recommend(DecisionInputs(
        data_sources=2,
        integrations=1,
        repeatable=True
    ))

    print(f"\nRecommendation: {recommendation.recommended_model.upper()}")
    print(f"Confidence: {recommendation.confidence:.0%}")
    print("\nReasoning:")
    for reason in recommendation.reasoning:
        print(f"  • {reason}")

    # Step 2: If it's productized, use product pricing
    if recommendation.recommended_model == 'productized':
        product_engine = ProductPricingEngine()
        inputs = product_engine.get_product_by_name('smb_insight_sprint')
        result = product_engine.calculate(inputs)

        print(f"\n{inputs.product_name}:")
        print(f"  Setup: ${result.suggested_one_time_price:,.0f}")
        print(f"  Annual Support: ${result.suggested_annual_support_price:,.0f}/year")
        print(f"  Year 1 Total: ${result.total_year_one_price:,.0f}")
        print(f"  Margin: {result.margin_pct:.1f}%")


def example_2_complex_data_pipeline():
    """Example 2: Complex data pipeline project."""

    print("\n" + "="*60)
    print("EXAMPLE 2: Complex Data Pipeline Project")
    print("="*60)

    # Define project scope
    inputs = ProjectInputs(
        discovery_days=3,
        build_days=15,
        qa_days=5,
        model_training_days=3,
        integrations_count=4,
        data_sources_count=6,
        pipelines_count=4,
        dashboards_count=3,
        rush=False,
        complexity_multiplier=1.2,
        client_annual_impact=500000
    )

    # Calculate pricing
    engine = ProjectPricingEngine()
    result = engine.calculate(inputs)

    print(f"\nProject Scope:")
    print(f"  Total Days: {result.total_days:.1f}")
    print(f"  Total Hours: {result.total_hours:.0f}")

    print(f"\n3-Tier Pricing:")
    print(f"  Essential: ${result.tier_essential:,.0f}")
    print(f"  Pro (Recommended): ${result.tier_pro:,.0f}")
    print(f"  Elite: ${result.tier_elite:,.0f}")

    print(f"\nValue Anchors: ${result.value_anchor_low:,.0f} - ${result.value_anchor_high:,.0f}")
    print(f"Effective Rate: ${result.effective_rate:.2f}/hr")
    print(f"Margin: {result.margin_pct:.1f}%")

    if result.within_value_range:
        print("✓ Pricing is within value anchor range")
    else:
        print("⚠️  Pricing exceeds value anchor - consider adjusting client impact estimate")


def example_3_ongoing_support_retainer():
    """Example 3: Ongoing support retainer."""

    print("\n" + "="*60)
    print("EXAMPLE 3: Ongoing Support Retainer")
    print("="*60)

    # Check if retainer is right model
    decision_engine = DecisionEngine()
    recommendation = decision_engine.recommend(DecisionInputs(
        monthly_hours=25,
        duration_months=12,
        recurring=True
    ))

    print(f"\nRecommendation: {recommendation.recommended_model.upper()}")
    print(f"Confidence: {recommendation.confidence:.0%}")

    # Calculate retainer pricing
    engine = RetainerPricingEngine()
    inputs = RetainerInputs(
        support_hours=20,
        monitoring_hours=4,
        roadmap_hours=2,
        reporting_hours=2,
        training_hours=1
    )
    result = engine.calculate(inputs)

    print(f"\nMonthly Hours: {result.total_monthly_hours:.0f}")
    print(f"\n3-Tier Options:")
    print(f"  Bronze (10% discount): ${result.bronze_monthly:,.0f}/mo")
    print(f"  Silver (20% discount): ${result.silver_monthly:,.0f}/mo")
    print(f"  Gold (30% discount): ${result.gold_monthly:,.0f}/mo")

    print(f"\nOne-time Setup Fee: ${result.setup_fee:,.0f}")
    print(f"Overage Rate: ${result.overage_rate:.2f}/hr")

    # Calculate annual value
    silver_annual = result.silver_monthly * 12 + result.setup_fee
    print(f"\nSilver Tier - Year 1 Total: ${silver_annual:,.0f}")


def example_4_rush_project():
    """Example 4: Rush project with 1.25x multiplier."""

    print("\n" + "="*60)
    print("EXAMPLE 4: Rush Project (1.25x multiplier)")
    print("="*60)

    # Normal project
    normal_inputs = ProjectInputs(
        discovery_days=2,
        build_days=8,
        qa_days=2
    )

    # Rush project
    rush_inputs = ProjectInputs(
        discovery_days=2,
        build_days=8,
        qa_days=2,
        rush=True
    )

    engine = ProjectPricingEngine()
    normal = engine.calculate(normal_inputs)
    rush = engine.calculate(rush_inputs)

    print(f"\nNormal Timeline:")
    print(f"  Days: {normal.total_days:.1f}")
    print(f"  Pro Price: ${normal.tier_pro:,.0f}")

    print(f"\nRush Timeline:")
    print(f"  Days: {rush.total_days:.1f}")
    print(f"  Pro Price: ${rush.tier_pro:,.0f}")

    premium = rush.tier_pro - normal.tier_pro
    print(f"\nRush Premium: ${premium:,.0f} ({premium/normal.tier_pro*100:.1f}%)")


def example_5_generate_full_quote():
    """Example 5: Generate a complete client quote."""

    print("\n" + "="*60)
    print("EXAMPLE 5: Complete Client Quote")
    print("="*60)

    client_name = "Acme Corp"
    project_description = "Sales dashboard with Salesforce integration"

    # Get recommendation
    decision_engine = DecisionEngine()
    recommendation = decision_engine.recommend(DecisionInputs(
        data_sources=1,
        integrations=1,
        monthly_hours=0,
        repeatable=False
    ))

    # Calculate project pricing
    inputs = ProjectInputs(
        discovery_days=2,
        build_days=8,
        qa_days=2,
        integrations_count=1,
        data_sources_count=1,
        pipelines_count=1,
        dashboards_count=2,
        client_annual_impact=250000
    )

    engine = ProjectPricingEngine()
    result = engine.calculate(inputs)

    # Generate quote
    quote = f"""
{'='*60}
PROPOSAL FOR: {client_name}
{'='*60}

Project: {project_description}

Recommended Model: {recommendation.recommended_model.upper()}
Confidence: {recommendation.confidence:.0%}

Scope:
  - Discovery: {inputs.discovery_days} days
  - Build: {inputs.build_days} days
  - QA: {inputs.qa_days} days
  - Data Sources: {inputs.data_sources_count}
  - Integrations: {inputs.integrations_count}
  - Dashboards: {inputs.dashboards_count}

Timeline: {result.total_days:.0f} days ({result.total_hours:.0f} hours)

PRICING OPTIONS:
─────────────────────────────────────────────────────────────

1. ESSENTIAL - Lean Scope
   ${result.tier_essential:,.0f}
   • Core deliverables only
   • Standard timeline
   • Email support

2. PRO - Standard Scope ★ RECOMMENDED
   ${result.tier_pro:,.0f}
   • Full scope with buffer
   • Revision rounds included
   • Priority support

3. ELITE - Expanded Scope
   ${result.tier_elite:,.0f}
   • Extended scope
   • Knowledge transfer
   • Premium support

Value Anchor: ${result.value_anchor_low:,.0f} - ${result.value_anchor_high:,.0f}
(Based on estimated ${inputs.client_annual_impact:,.0f} annual impact)

Next Steps:
"""

    for step in recommendation.next_steps:
        quote += f"  → {step}\n"

    print(quote)


if __name__ == '__main__':
    # Run all examples
    example_1_simple_dashboard_project()
    example_2_complex_data_pipeline()
    example_3_ongoing_support_retainer()
    example_4_rush_project()
    example_5_generate_full_quote()

    print("\n" + "="*60)
    print("All examples completed!")
    print("="*60 + "\n")
