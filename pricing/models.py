"""
Data models for pricing system.
All dataclasses with validation and defaults.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
from datetime import datetime


@dataclass
class EconomicsConfig:
    """Global business economics inputs."""

    # Primary inputs
    annual_income_target: float = 150000
    overhead_multiplier: float = 1.3
    weeks_off_per_year: int = 8
    hours_per_week: int = 40
    utilization_rate: float = 0.6
    positioning_premium: float = 0.5
    minimum_engagement: float = 3000
    focus_hours_per_day: int = 6

    # Multipliers
    rush_multiplier: float = 1.25
    complexity_multiplier_default: float = 1.0

    # Value anchoring
    value_anchor_low_pct: float = 0.05
    value_anchor_high_pct: float = 0.20

    # Derived (calculated properties)
    @property
    def billable_hours_per_year(self) -> float:
        """Calculate billable hours per year."""
        weeks_worked = 52 - self.weeks_off_per_year
        total_hours = weeks_worked * self.hours_per_week
        return total_hours * self.utilization_rate

    @property
    def base_hourly_floor(self) -> float:
        """Calculate minimum hourly rate to hit income target."""
        total_cost = self.annual_income_target * self.overhead_multiplier
        return total_cost / self.billable_hours_per_year

    @property
    def premium_hourly(self) -> float:
        """Calculate suggested hourly rate with positioning premium."""
        premium = self.base_hourly_floor * (1 + self.positioning_premium)
        return min(premium, 500)  # Cap at $500/hr


@dataclass
class ProjectInputs:
    """Inputs for project pricing calculation."""

    # Time allocations (days)
    discovery_days: float = 2.0
    build_days: float = 10.0
    qa_days: float = 3.0
    model_training_days: float = 0.0

    # Deliverables (count)
    integrations_count: int = 2
    data_sources_count: int = 3
    pipelines_count: int = 2
    dashboards_count: int = 2

    # Overhead factors
    meetings_admin_pct: float = 0.15
    revision_rounds: int = 1
    risk_buffer_pct: float = 0.20

    # Costs
    contractor_costs: float = 0.0
    tooling_costs: float = 300.0

    # Multipliers
    rush: bool = False
    complexity_multiplier: float = 1.0

    # Value anchoring
    client_annual_impact: float = 200000.0


@dataclass
class ProjectPricingResult:
    """Output from project pricing calculation."""

    # Time calculations
    base_days: float
    deliverable_days: float
    data_integration_days: float
    subtotal_days: float
    total_days: float
    total_hours: float

    # Cost calculations
    labor_floor: float
    labor_suggested: float
    direct_costs: float
    price_floor: float

    # Value anchors
    value_anchor_low: float
    value_anchor_high: float

    # Tiered pricing
    tier_essential: float
    tier_pro: float
    tier_elite: float

    # Metadata
    hourly_rate: float
    effective_rate: float
    margin_pct: float
    within_value_range: bool

    # Reasoning
    calculation_notes: List[str] = field(default_factory=list)


@dataclass
class RetainerInputs:
    """Inputs for retainer pricing."""

    # Monthly hours allocation
    support_hours: float = 20.0
    monitoring_hours: float = 4.0
    roadmap_hours: float = 1.0
    reporting_hours: float = 2.0
    training_hours: float = 2.0

    # Costs
    monthly_tooling: float = 150.0

    # Setup
    setup_fee: float = 2000.0

    # Tier discounts
    bronze_discount_pct: float = 0.10
    silver_discount_pct: float = 0.20
    gold_discount_pct: float = 0.30

    # Overage
    overage_multiplier: float = 1.25


@dataclass
class RetainerPricingResult:
    """Output from retainer pricing."""

    total_monthly_hours: float
    base_monthly_labor: float
    monthly_tooling: float
    overage_rate: float

    # Tiered pricing
    bronze_monthly: float
    silver_monthly: float
    gold_monthly: float

    setup_fee: float

    # Metadata
    hourly_rate: float
    effective_rates: Dict[str, float]


@dataclass
class ProductInputs:
    """Inputs for productized offering."""

    product_name: str = "SMB Insight Sprint"
    build_hours: float = 24.0
    support_hours_per_customer_per_year: float = 5.0
    tooling_cost_per_customer_per_year: float = 50.0
    expected_customers_per_year: int = 20
    target_margin_build_pct: float = 0.50
    target_margin_support_pct: float = 0.30


@dataclass
class ProductPricingResult:
    """Output from productized pricing."""

    build_cost_pool: float
    per_customer_build_cost: float
    suggested_one_time_price: float

    annual_support_cost_per_customer: float
    suggested_annual_support_price: float

    total_year_one_price: float
    margin_pct: float


@dataclass
class DecisionInputs:
    """Inputs for decision engine."""

    monthly_hours: float = 0
    duration_months: int = 0
    recurring: bool = False

    data_sources: int = 1
    integrations: int = 0
    model_training: bool = False

    risk_buffer_pct: float = 0.20
    repeatable: bool = False
    uncertainty_level: str = "medium"  # low, medium, high
    default_days: float = 0.0


@dataclass
class DecisionResult:
    """Output from decision engine."""

    recommended_model: str  # 'project', 'retainer', 'productized', 'paid_discovery'
    confidence: float  # 0.0-1.0
    reasoning: List[str]
    next_steps: List[str]
    alternative_models: List[str]
