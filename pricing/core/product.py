"""
Productized offering pricing.
Implements formulas from Excel "Magic Product" sheet.
"""

import yaml
from pricing.models import ProductInputs, ProductPricingResult
from pricing.core.economics import EconomicsCalculator


class ProductPricingEngine:
    """Calculate pricing for productized offerings."""

    def __init__(
        self,
        economics_path: str = "pricing/config/economics.yaml",
        products_path: str = "pricing/config/products.yaml"
    ):
        """Load configs."""
        self.economics = EconomicsCalculator(economics_path)

        with open(products_path) as f:
            self.products = yaml.safe_load(f)['products']

    def calculate(self, inputs: ProductInputs) -> ProductPricingResult:
        """
        Calculate productized pricing.

        Formula matches Excel "Magic Product" sheet.

        Args:
            inputs: Product configuration

        Returns:
            ProductPricingResult with setup + annual support pricing
        """
        rates = self.economics.get_hourly_rates()
        premium_hourly = rates['premium']

        # Build cost pool (one-time development)
        build_cost = inputs.build_hours * premium_hourly

        # Allocate build cost across expected customers
        per_customer_build = build_cost / inputs.expected_customers_per_year

        # Apply target margin to get suggested price
        suggested_one_time = per_customer_build / (1 - inputs.target_margin_build_pct)

        # Annual support cost per customer
        support_labor = inputs.support_hours_per_customer_per_year * premium_hourly
        annual_support_cost = support_labor + inputs.tooling_cost_per_customer_per_year

        # Apply target margin
        suggested_annual_support = annual_support_cost / (1 - inputs.target_margin_support_pct)

        # Total year 1
        total_year_one = suggested_one_time + suggested_annual_support

        # Overall margin
        total_cost = per_customer_build + annual_support_cost
        margin_pct = ((total_year_one - total_cost) / total_year_one) * 100

        return ProductPricingResult(
            build_cost_pool=build_cost,
            per_customer_build_cost=per_customer_build,
            suggested_one_time_price=suggested_one_time,
            annual_support_cost_per_customer=annual_support_cost,
            suggested_annual_support_price=suggested_annual_support,
            total_year_one_price=total_year_one,
            margin_pct=margin_pct
        )

    def get_product_by_name(self, product_name: str) -> ProductInputs:
        """
        Load product config by name.

        Args:
            product_name: Product key from products.yaml

        Returns:
            ProductInputs with defaults from config
        """
        if product_name not in self.products:
            available = list(self.products.keys())
            raise ValueError(f"Product '{product_name}' not found. Available: {available}")

        product = self.products[product_name]

        return ProductInputs(
            product_name=product['name'],
            build_hours=product['build_hours'],
            support_hours_per_customer_per_year=product['support_hours_per_year'],
            tooling_cost_per_customer_per_year=product['tooling_cost_per_year'],
            expected_customers_per_year=product['expected_customers_per_year'],
            target_margin_build_pct=product['target_margin_build'],
            target_margin_support_pct=product['target_margin_support']
        )
