"""
Tests for productized pricing engine.
"""

import pytest
from pricing.core.product import ProductPricingEngine
from pricing.models import ProductInputs


def test_default_product_pricing():
    """Test default product pricing."""
    engine = ProductPricingEngine()
    inputs = ProductInputs()
    result = engine.calculate(inputs)

    # Build cost should be build_hours * premium_hourly
    # With 24 hours @ $276.99 = ~$6,648
    assert abs(result.build_cost_pool - 6648) < 10

    # Per customer build cost should be pool / expected customers
    # ~$6,648 / 20 = ~$332
    assert abs(result.per_customer_build_cost - 332) < 10

    # Margin should be positive
    assert result.margin_pct > 0


def test_product_by_name():
    """Test loading product by name."""
    engine = ProductPricingEngine()

    # Test SMB Insight Sprint
    inputs = engine.get_product_by_name('smb_insight_sprint')
    assert inputs.product_name == "SMB Insight Sprint"
    assert inputs.build_hours == 24
    assert inputs.expected_customers_per_year == 20

    # Test invalid product
    with pytest.raises(ValueError):
        engine.get_product_by_name('invalid_product')


def test_margin_targets():
    """Test that margins hit targets."""
    engine = ProductPricingEngine()

    inputs = ProductInputs(
        build_hours=24,
        expected_customers_per_year=20,
        target_margin_build_pct=0.50,
        target_margin_support_pct=0.30
    )

    result = engine.calculate(inputs)

    # Overall margin should be positive and reasonable
    assert result.margin_pct > 30
    assert result.margin_pct < 70
