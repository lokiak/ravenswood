"""
Test Chicago SMB pricing after AI-assisted development adjustments.
"""

from pricing.models import ProjectInputs
from pricing.core.project import ProjectPricingEngine

# Initialize engine
engine = ProjectPricingEngine(
    economics_path="pricing/config/economics.yaml",
    rules_path="pricing/config/project_rules.yaml"
)

# Chicago SMB specs (realistic for AI-assisted development)
# User reported 10-15 hours actual time = ~1.7-2.5 days at 6 hrs/day
inputs = ProjectInputs(
    discovery_days=0.5,          # 3 hours with AI
    build_days=1.0,              # 6 hours with AI
    qa_days=0.3,                 # 2 hours with AI
    model_training_days=0,
    pipelines_count=2,
    dashboards_count=2,
    data_sources_count=3,
    integrations_count=2,
    meetings_admin_pct=0.05,     # Reduced for solo work
    revision_rounds=1,
    risk_buffer_pct=0.10,        # Reduced for AI-assisted
    complexity_multiplier=1.0,
    rush=False,
    tooling_costs=0,
    contractor_costs=0,
    client_annual_impact=50000
)

# Calculate
result = engine.calculate(inputs)

# Display results
print("\n" + "="*60)
print("CHICAGO SMB MARKET RADAR - AI-ASSISTED PRICING")
print("="*60)
print(f"\nBase days: {result.base_days:.1f}")
print(f"Deliverable days: {result.deliverable_days:.1f}")
print(f"Data/integration days: {result.data_integration_days:.1f}")
print(f"Subtotal days: {result.subtotal_days:.1f}")
print(f"Total days (with overhead): {result.total_days:.1f}")
print(f"Total hours: {result.total_hours:.0f}")

print(f"\nHourly rate: ${result.hourly_rate:.2f}")
print(f"Effective rate: ${result.effective_rate:.2f}")

print(f"\nLabor floor: ${result.labor_floor:,.2f}")
print(f"Labor suggested: ${result.labor_suggested:,.2f}")
print(f"Direct costs: ${result.direct_costs:,.2f}")

print(f"\n{'='*60}")
print("3-TIER PRICING")
print("="*60)
print(f"Essential (0.9x): ${result.tier_essential:,.2f}")
print(f"Pro (1.25x):      ${result.tier_pro:,.2f}")
print(f"Elite (1.6x):     ${result.tier_elite:,.2f}")

print(f"\nMargin: {result.margin_pct:.1f}%")
print(f"Within value range: {result.within_value_range}")

print(f"\n{'='*60}")
print("CALCULATION NOTES")
print("="*60)
for note in result.calculation_notes:
    print(f"  {note}")

print(f"\n{'='*60}")
print("REALITY CHECK")
print("="*60)
print(f"Calculator Pro Tier: ${result.tier_pro:,.2f}")
print(f"Market Reality:      $3,000 - $5,000")
print(f"Ratio:               {result.tier_pro / 4000:.1f}x")
print("="*60 + "\n")
