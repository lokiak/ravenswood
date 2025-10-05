"""
Tests for retainer pricing engine.
"""

import pytest
from pricing.core.retainer import RetainerPricingEngine
from pricing.models import RetainerInputs


def test_default_retainer_pricing():
    """Test default retainer pricing."""
    engine = RetainerPricingEngine()
    inputs = RetainerInputs()
    result = engine.calculate(inputs)

    # Total hours should be sum of all components
    expected_hours = 20 + 4 + 1 + 2 + 2  # 29 hours
    assert result.total_monthly_hours == expected_hours

    # Bronze should be 10% discount
    # Silver should be 20% discount
    # Gold should be 30% discount
    assert result.bronze_monthly > result.silver_monthly > result.gold_monthly

    # Setup fee should match input
    assert result.setup_fee == 2000


def test_tier_discounts():
    """Test tier discount calculations."""
    engine = RetainerPricingEngine()
    inputs = RetainerInputs()
    result = engine.calculate(inputs)

    # Verify discount percentages
    full_price = result.base_monthly_labor + inputs.monthly_tooling

    assert abs(result.bronze_monthly - (full_price * 0.9)) < 1
    assert abs(result.silver_monthly - (full_price * 0.8)) < 1
    assert abs(result.gold_monthly - (full_price * 0.7)) < 1


def test_overage_rate():
    """Test overage rate calculation."""
    engine = RetainerPricingEngine()
    inputs = RetainerInputs()
    result = engine.calculate(inputs)

    # Overage should be 1.25x premium hourly
    expected_overage = result.hourly_rate * 1.25
    assert abs(result.overage_rate - expected_overage) < 0.01
