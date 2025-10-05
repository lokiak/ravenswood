"""
Tests for decision engine.
"""

import pytest
from pricing.core.decision import DecisionEngine
from pricing.models import DecisionInputs


def test_retainer_recommendation():
    """Test retainer recommendation."""
    engine = DecisionEngine()

    inputs = DecisionInputs(
        monthly_hours=20,
        duration_months=6,
        recurring=True
    )

    result = engine.recommend(inputs)

    assert result.recommended_model == 'retainer'
    assert result.confidence >= 0.90


def test_productized_recommendation():
    """Test productized recommendation."""
    engine = DecisionEngine()

    inputs = DecisionInputs(
        data_sources=2,
        integrations=1,
        model_training=False,
        repeatable=True
    )

    result = engine.recommend(inputs)

    assert result.recommended_model == 'productized'
    assert result.confidence >= 0.80


def test_paid_discovery_recommendation():
    """Test paid discovery recommendation."""
    engine = DecisionEngine()

    inputs = DecisionInputs(
        risk_buffer_pct=0.35
    )

    result = engine.recommend(inputs)

    assert result.recommended_model == 'paid_discovery'
    assert result.confidence >= 0.80


def test_default_project_recommendation():
    """Test default project recommendation."""
    engine = DecisionEngine()

    # Generic inputs that don't match specific rules
    inputs = DecisionInputs(
        monthly_hours=10,
        data_sources=5,
        integrations=3
    )

    result = engine.recommend(inputs)

    assert result.recommended_model == 'project'
    assert len(result.reasoning) > 0
    assert len(result.next_steps) > 0
