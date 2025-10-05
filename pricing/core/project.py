"""
Project pricing engine.
Implements all formulas from Excel "Project Estimator" sheet.
"""

import yaml
from pricing.models import ProjectInputs, ProjectPricingResult, EconomicsConfig
from pricing.core.economics import EconomicsCalculator


class ProjectPricingEngine:
    """Calculate project pricing with 3-tier output."""

    def __init__(
        self,
        economics_path: str = "pricing/config/economics.yaml",
        rules_path: str = "pricing/config/project_rules.yaml"
    ):
        """Load configs."""
        self.economics = EconomicsCalculator(economics_path)

        with open(rules_path) as f:
            self.rules = yaml.safe_load(f)

    def calculate(self, inputs: ProjectInputs) -> ProjectPricingResult:
        """
        Calculate project pricing.

        Exact replication of Excel "Project Estimator" formulas.

        Args:
            inputs: Project scope inputs

        Returns:
            ProjectPricingResult with 3-tier pricing
        """
        rates = self.economics.get_hourly_rates()
        premium_hourly = rates['premium']
        base_hourly = rates['base_floor']
        focus_hours_per_day = 6

        # PHASE 1: Base days
        base_days = (
            inputs.discovery_days +
            inputs.build_days +
            inputs.qa_days +
            inputs.model_training_days
        )

        # PHASE 2: Deliverables
        deliverable_days = (
            inputs.pipelines_count * self.rules['deliverable_costs']['pipeline'] +
            inputs.dashboards_count * self.rules['deliverable_costs']['dashboard']
        )

        # PHASE 3: Data & integrations
        data_integration_days = (
            inputs.data_sources_count * self.rules['deliverable_costs']['data_source'] +
            inputs.integrations_count * self.rules['deliverable_costs']['integration']
        )

        # PHASE 4: Subtotal
        subtotal_days = base_days + deliverable_days + data_integration_days

        # PHASE 5: Apply overhead
        # Meetings/admin uplift
        after_meetings = subtotal_days * (1 + inputs.meetings_admin_pct)

        # Revisions uplift (each revision adds a % of original, not 100%)
        revision_effort_pct = self.rules['overhead'].get('revision_effort_pct', 0.30)
        after_revisions = after_meetings * (1 + inputs.revision_rounds * revision_effort_pct)

        # Risk buffer
        after_risk = after_revisions * (1 + inputs.risk_buffer_pct)

        # PHASE 6: Apply multipliers
        total_days = after_risk
        if inputs.rush:
            total_days *= self.economics.config.rush_multiplier
        total_days *= inputs.complexity_multiplier

        # PHASE 7: Convert to hours
        total_hours = total_days * focus_hours_per_day

        # PHASE 8: Calculate costs
        labor_floor = total_hours * base_hourly
        labor_suggested = total_hours * premium_hourly
        direct_costs = inputs.tooling_costs + inputs.contractor_costs
        price_floor = labor_suggested + direct_costs

        # PHASE 9: Value anchors
        value_low = inputs.client_annual_impact * self.economics.config.value_anchor_low_pct
        value_high = inputs.client_annual_impact * self.economics.config.value_anchor_high_pct

        # PHASE 10: 3-tier pricing
        tiers = self.rules['project_tiers']
        tier_essential = price_floor * tiers[0]['multiplier']
        tier_pro = price_floor * tiers[1]['multiplier']
        tier_elite = price_floor * tiers[2]['multiplier']

        # PHASE 11: Validation
        within_value_range = tier_pro <= value_high

        # PHASE 12: Metadata
        effective_rate = tier_pro / total_hours
        margin_pct = ((tier_pro - (labor_floor + direct_costs)) / tier_pro) * 100

        # PHASE 13: Calculation notes
        notes = [
            f"Base days: {base_days:.1f}",
            f"Deliverables: {deliverable_days:.1f} days",
            f"Data/integrations: {data_integration_days:.1f} days",
            f"After overhead: {after_risk:.1f} days",
            f"Total: {total_days:.1f} days = {total_hours:.0f} hours",
        ]

        if inputs.rush:
            notes.append(f"Rush multiplier applied: {self.economics.config.rush_multiplier}x")

        if inputs.complexity_multiplier != 1.0:
            notes.append(f"Complexity multiplier: {inputs.complexity_multiplier}x")

        if not within_value_range:
            notes.append(f"WARNING: Price exceeds value anchor (${value_high:,.0f})")

        # Validation warnings for unrealistic pricing
        warnings = self._validate_pricing(result_dict := {
            'hourly_rate': premium_hourly,
            'effective_rate': effective_rate,
            'tier_pro': tier_pro,
            'total_hours': total_hours,
            'total_days': total_days
        })
        notes.extend(warnings)

        return ProjectPricingResult(
            base_days=base_days,
            deliverable_days=deliverable_days,
            data_integration_days=data_integration_days,
            subtotal_days=subtotal_days,
            total_days=total_days,
            total_hours=total_hours,
            labor_floor=labor_floor,
            labor_suggested=labor_suggested,
            direct_costs=direct_costs,
            price_floor=price_floor,
            value_anchor_low=value_low,
            value_anchor_high=value_high,
            tier_essential=tier_essential,
            tier_pro=tier_pro,
            tier_elite=tier_elite,
            hourly_rate=premium_hourly,
            effective_rate=effective_rate,
            margin_pct=margin_pct,
            within_value_range=within_value_range,
            calculation_notes=notes
        )

    def _validate_pricing(self, result: dict) -> list:
        """
        Validate pricing against market benchmarks and warn if unrealistic.

        Args:
            result: Dict with pricing metrics

        Returns:
            List of warning messages
        """
        warnings = []

        # Check 1: Hourly rate vs freelance market (2024)
        if result['hourly_rate'] > 200:
            warnings.append(f"WARN: Hourly rate ${result['hourly_rate']:.0f}/hr exceeds typical freelance range ($75-150/hr)")
        elif result['hourly_rate'] > 150:
            warnings.append(f"Note: Hourly rate ${result['hourly_rate']:.0f}/hr is at high end of freelance market")

        # Check 2: Effective rate vs base rate (should be close)
        rate_diff_pct = abs(result['effective_rate'] - result['hourly_rate']) / result['hourly_rate']
        if rate_diff_pct > 0.5:
            warnings.append(f"WARNING: Effective rate ${result['effective_rate']:.0f}/hr differs significantly from base rate (check tier multipliers)")

        # Check 3: Total hours vs days (sanity check)
        implied_hours_per_day = result['total_hours'] / result['total_days'] if result['total_days'] > 0 else 0
        if implied_hours_per_day > 8:
            warnings.append(f"WARNING: Implied {implied_hours_per_day:.1f} hrs/day seems high (typically 6-8 hrs)")

        # Check 4: Project size vs typical freelance projects
        if result['tier_pro'] > 100000:
            warnings.append(f"LARGE PROJECT: ${result['tier_pro']:,.0f} is above typical solo freelance scope (review team needs)")
        elif result['tier_pro'] > 50000:
            warnings.append(f"Mid-size project: ${result['tier_pro']:,.0f} - consider milestone payments")

        # Check 5: Days vs hours efficiency
        if result['total_days'] > 100:
            warnings.append(f"Long timeline: {result['total_days']:.0f} days (~{result['total_days']/22:.1f} months) - consider phasing")

        return warnings
