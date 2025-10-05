"""
Tests for economics calculator.
"""

import pytest
from pricing.core.economics import EconomicsCalculator


def test_hourly_rate_calculations():
    """Test hourly rate calculations."""
    calc = EconomicsCalculator()
    rates = calc.get_hourly_rates()

    # Expected values from dynamic calculation
    # (52 - 8 weeks off) * 40 hrs/week * 0.6 utilization = 1056 hours
    assert abs(rates['billable_hours_per_year'] - 1056) < 1
    # ($150k * 1.3 overhead) / 1056 hours = $184.66
    assert abs(rates['base_floor'] - 184.66) < 1
    # $184.66 * 1.5 positioning premium = $276.99
    assert abs(rates['premium'] - 276.99) < 1


def test_income_target_validation():
    """Test income target validation."""
    calc = EconomicsCalculator()

    # Test with rates that meet target
    result = calc.validate_target_income({
        'hourly_rate': 276.99,
        'annual_hours': 1056
    })

    assert result['meets_target'] is True
    assert result['net_income'] >= 150000

    # Test with rates that don't meet target
    result_low = calc.validate_target_income({
        'hourly_rate': 50,
        'annual_hours': 1800
    })

    assert result_low['meets_target'] is False
    assert result_low['shortfall'] > 0
