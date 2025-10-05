"""
Economics calculator.
Implements all formulas from Excel "Inputs" sheet.
"""

import yaml
from pathlib import Path
from typing import Dict
from pricing.models import EconomicsConfig


class EconomicsCalculator:
    """Calculate hourly rates and economics."""

    def __init__(self, config_path: str = "pricing/config/economics.yaml"):
        """Load economics config."""
        with open(config_path) as f:
            config_data = yaml.safe_load(f)['economics']

        self.config = EconomicsConfig(**config_data)

    def get_hourly_rates(self) -> Dict[str, float]:
        """
        Get all hourly rate calculations.

        Returns:
            Dict with: base_floor, premium, illustrative_high
        """
        return {
            'base_floor': self.config.base_hourly_floor,
            'premium': self.config.premium_hourly,
            'illustrative_high': 500.0,
            'billable_hours_per_year': self.config.billable_hours_per_year
        }

    def validate_target_income(self, proposed_rates: Dict[str, float]) -> Dict:
        """
        Validate if proposed rates hit income target.

        Args:
            proposed_rates: Dict with 'hourly_rate' and 'annual_hours'

        Returns:
            Validation result with income projection
        """
        hourly = proposed_rates.get('hourly_rate', self.config.premium_hourly)
        hours = proposed_rates.get('annual_hours', self.config.billable_hours_per_year)

        gross_income = hourly * hours
        net_income = gross_income / self.config.overhead_multiplier

        meets_target = net_income >= self.config.annual_income_target
        shortfall = self.config.annual_income_target - net_income if not meets_target else 0

        return {
            'gross_income': gross_income,
            'net_income': net_income,
            'target': self.config.annual_income_target,
            'meets_target': meets_target,
            'shortfall': shortfall,
            'surplus_pct': ((net_income - self.config.annual_income_target) /
                           self.config.annual_income_target * 100) if meets_target else 0
        }
