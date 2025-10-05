"""
Retainer pricing engine.
Implements formulas from Excel "Retainer Builder" sheet.
"""

import yaml
from pricing.models import RetainerInputs, RetainerPricingResult
from pricing.core.economics import EconomicsCalculator


class RetainerPricingEngine:
    """Calculate retainer pricing with Bronze/Silver/Gold tiers."""

    def __init__(
        self,
        economics_path: str = "pricing/config/economics.yaml",
        tiers_path: str = "pricing/config/retainer_tiers.yaml"
    ):
        """Load configs."""
        self.economics = EconomicsCalculator(economics_path)

        with open(tiers_path) as f:
            self.config = yaml.safe_load(f)

    def calculate(self, inputs: RetainerInputs) -> RetainerPricingResult:
        """
        Calculate retainer pricing.

        Args:
            inputs: Retainer configuration

        Returns:
            RetainerPricingResult with 3 tier options
        """
        rates = self.economics.get_hourly_rates()
        premium_hourly = rates['premium']

        # Total monthly hours
        total_hours = (
            inputs.support_hours +
            inputs.monitoring_hours +
            inputs.roadmap_hours +
            inputs.reporting_hours +
            inputs.training_hours
        )

        # Base monthly labor cost
        base_labor = total_hours * premium_hourly

        # Overage rate
        overage_rate = premium_hourly * inputs.overage_multiplier

        # Calculate tiered pricing (with discounts)
        full_price = base_labor + inputs.monthly_tooling

        bronze = full_price * (1 - inputs.bronze_discount_pct)
        silver = full_price * (1 - inputs.silver_discount_pct)
        gold = full_price * (1 - inputs.gold_discount_pct)

        # Effective hourly rates per tier
        effective_rates = {
            'bronze': bronze / total_hours,
            'silver': silver / total_hours,
            'gold': gold / total_hours
        }

        return RetainerPricingResult(
            total_monthly_hours=total_hours,
            base_monthly_labor=base_labor,
            monthly_tooling=inputs.monthly_tooling,
            overage_rate=overage_rate,
            bronze_monthly=bronze,
            silver_monthly=silver,
            gold_monthly=gold,
            setup_fee=inputs.setup_fee,
            hourly_rate=premium_hourly,
            effective_rates=effective_rates
        )
