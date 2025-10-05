"""
Integration examples showing how to use the pricing system
with other parts of the Ravenswood repository.
"""

import sys
sys.path.insert(0, '/Users/loki/Downloads/ravenswood_main')

from pricing.core.economics import EconomicsCalculator
from pricing.core.project import ProjectPricingEngine
from pricing.core.decision import DecisionEngine
from pricing.models import ProjectInputs, DecisionInputs


def integrate_with_crm():
    """
    Example: Integrate with CRM to automatically price leads.

    This shows how you might:
    1. Pull lead data from CRM
    2. Use decision engine to recommend model
    3. Calculate pricing
    4. Store back in CRM
    """

    print("\n" + "="*60)
    print("CRM INTEGRATION EXAMPLE")
    print("="*60)

    # Simulate CRM lead data
    crm_lead = {
        'company': 'TechCorp',
        'contact': 'Jane Smith',
        'requirements': {
            'data_sources': 3,
            'integrations': 2,
            'monthly_hours': 15,
            'duration_months': 6,
            'recurring': True
        },
        'estimated_impact': 300000
    }

    print(f"\nLead: {crm_lead['company']}")
    print(f"Contact: {crm_lead['contact']}")

    # Step 1: Get recommendation
    decision_engine = DecisionEngine()
    decision = decision_engine.recommend(DecisionInputs(**crm_lead['requirements']))

    print(f"\nRecommended Model: {decision.recommended_model.upper()}")
    print(f"Confidence: {decision.confidence:.0%}")

    # Step 2: Calculate pricing based on recommendation
    if decision.recommended_model == 'project':
        engine = ProjectPricingEngine()
        inputs = ProjectInputs(
            data_sources_count=crm_lead['requirements']['data_sources'],
            integrations_count=crm_lead['requirements']['integrations'],
            client_annual_impact=crm_lead['estimated_impact']
        )
        result = engine.calculate(inputs)

        # Data to store back in CRM
        crm_update = {
            'pricing_model': 'project',
            'price_low': result.tier_essential,
            'price_mid': result.tier_pro,
            'price_high': result.tier_elite,
            'estimated_hours': result.total_hours,
            'estimated_days': result.total_days,
            'margin_pct': result.margin_pct
        }

        print(f"\nPricing to store in CRM:")
        for key, value in crm_update.items():
            if 'price' in key:
                print(f"  {key}: ${value:,.0f}")
            elif 'pct' in key:
                print(f"  {key}: {value:.1f}%")
            else:
                print(f"  {key}: {value}")


def validate_income_targets():
    """
    Example: Validate that current pricing hits income targets.

    This helps ensure your pricing strategy aligns with business goals.
    """

    print("\n" + "="*60)
    print("INCOME TARGET VALIDATION")
    print("="*60)

    calc = EconomicsCalculator()

    # Scenario 1: Current pricing
    rates = calc.get_hourly_rates()
    validation = calc.validate_target_income({
        'hourly_rate': rates['premium'],
        'annual_hours': rates['billable_hours_per_year']
    })

    print(f"\nCurrent Pricing:")
    print(f"  Hourly Rate: ${rates['premium']:.2f}")
    print(f"  Annual Hours: {rates['billable_hours_per_year']:.0f}")
    print(f"  Gross Income: ${validation['gross_income']:,.0f}")
    print(f"  Net Income: ${validation['net_income']:,.0f}")
    print(f"  Target: ${validation['target']:,.0f}")
    print(f"  Status: {'✓ MEETS TARGET' if validation['meets_target'] else '✗ BELOW TARGET'}")

    if validation['meets_target']:
        print(f"  Surplus: {validation['surplus_pct']:.1f}%")
    else:
        print(f"  Shortfall: ${validation['shortfall']:,.0f}")

    # Scenario 2: What if we work more hours?
    print(f"\nWhat if we increase utilization to 70%?")

    # Recalculate with higher utilization
    # (52 - 8 weeks) * 40 hrs * 0.70 = 1232 hours
    new_hours = 44 * 40 * 0.70
    validation_70 = calc.validate_target_income({
        'hourly_rate': rates['premium'],
        'annual_hours': new_hours
    })

    print(f"  Annual Hours: {new_hours:.0f}")
    print(f"  Net Income: ${validation_70['net_income']:,.0f}")
    print(f"  Surplus: {validation_70['surplus_pct']:.1f}%")


def batch_price_multiple_opportunities():
    """
    Example: Batch price multiple opportunities.

    Useful for:
    - Quarterly planning
    - Pipeline forecasting
    - Capacity planning
    """

    print("\n" + "="*60)
    print("BATCH PRICING EXAMPLE")
    print("="*60)

    opportunities = [
        {
            'name': 'Opp A - Dashboard',
            'days': 15,
            'sources': 2,
            'integrations': 1
        },
        {
            'name': 'Opp B - Data Pipeline',
            'days': 30,
            'sources': 5,
            'integrations': 3
        },
        {
            'name': 'Opp C - Analytics Platform',
            'days': 45,
            'sources': 8,
            'integrations': 4
        }
    ]

    engine = ProjectPricingEngine()
    total_revenue = 0
    total_hours = 0

    print("\nOpportunity Pipeline:")
    print("-" * 60)

    for opp in opportunities:
        inputs = ProjectInputs(
            build_days=opp['days'],
            data_sources_count=opp['sources'],
            integrations_count=opp['integrations']
        )

        result = engine.calculate(inputs)

        print(f"\n{opp['name']}")
        print(f"  Pro Price: ${result.tier_pro:,.0f}")
        print(f"  Hours: {result.total_hours:.0f}")
        print(f"  Days: {result.total_days:.1f}")

        total_revenue += result.tier_pro
        total_hours += result.total_hours

    print("\n" + "-" * 60)
    print(f"Total Pipeline Value: ${total_revenue:,.0f}")
    print(f"Total Hours Required: {total_hours:.0f}")
    print(f"Average Rate: ${total_revenue/total_hours:.2f}/hr")

    # Capacity check
    billable_hours_per_quarter = 1056 / 4  # 264 hours
    print(f"\nCapacity Analysis:")
    print(f"  Available Hours (Q): {billable_hours_per_quarter:.0f}")
    print(f"  Required Hours: {total_hours:.0f}")

    if total_hours > billable_hours_per_quarter:
        print(f"  ⚠️  OVER CAPACITY by {total_hours - billable_hours_per_quarter:.0f} hours")
        print(f"     Consider: Hiring, phasing, or declining work")
    else:
        print(f"  ✓ WITHIN CAPACITY")
        remaining = billable_hours_per_quarter - total_hours
        print(f"     Remaining capacity: {remaining:.0f} hours")


def custom_pricing_rules():
    """
    Example: Apply custom pricing rules or discounts.

    Shows how to:
    1. Calculate base pricing
    2. Apply custom adjustments
    3. Document reasoning
    """

    print("\n" + "="*60)
    print("CUSTOM PRICING RULES")
    print("="*60)

    # Base calculation
    engine = ProjectPricingEngine()
    inputs = ProjectInputs(
        build_days=20,
        data_sources_count=4,
        integrations_count=2
    )

    result = engine.calculate(inputs)

    print(f"\nBase Pro Price: ${result.tier_pro:,.0f}")

    # Apply custom rules
    adjustments = []

    # Rule 1: Existing client discount (10%)
    existing_client = True
    if existing_client:
        discount = result.tier_pro * 0.10
        result.tier_pro -= discount
        adjustments.append(f"Existing client discount: -${discount:,.0f}")

    # Rule 2: Multi-project bundle (5% additional)
    multi_project = True
    if multi_project:
        discount = result.tier_pro * 0.05
        result.tier_pro -= discount
        adjustments.append(f"Multi-project bundle: -${discount:,.0f}")

    # Rule 3: Referral bonus ($2k off)
    referred_by = "Acme Corp"
    if referred_by:
        discount = 2000
        result.tier_pro -= discount
        adjustments.append(f"Referral from {referred_by}: -${discount:,.0f}")

    print(f"\nAdjustments:")
    for adj in adjustments:
        print(f"  • {adj}")

    print(f"\nFinal Pro Price: ${result.tier_pro:,.0f}")
    print(f"Total Discount: {(1 - result.tier_pro/106000)*100:.1f}%")


if __name__ == '__main__':
    integrate_with_crm()
    validate_income_targets()
    batch_price_multiple_opportunities()
    custom_pricing_rules()

    print("\n" + "="*60)
    print("Integration examples completed!")
    print("="*60 + "\n")
