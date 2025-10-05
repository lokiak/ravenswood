"""
Decision tree engine for model recommendation.
Implements logic from Excel "Decision Engine" sheet.
"""

import yaml
from typing import Dict, Any
from pricing.models import DecisionInputs, DecisionResult


class DecisionEngine:
    """Recommend pricing model based on project characteristics."""

    def __init__(self, config_path: str = "pricing/config/decision_tree.yaml"):
        """Load decision tree rules."""
        with open(config_path) as f:
            config = yaml.safe_load(f)
            self.rules = sorted(config['rules'], key=lambda r: r['priority'])

    def recommend(self, inputs: DecisionInputs) -> DecisionResult:
        """
        Evaluate decision tree and recommend model.

        Args:
            inputs: Project characteristics

        Returns:
            DecisionResult with recommendation and reasoning
        """
        # Convert inputs to dict for evaluation
        inputs_dict = vars(inputs)

        # Evaluate rules in priority order
        for rule in self.rules:
            if self._evaluate_conditions(rule['conditions'], inputs_dict):
                # Format reasoning with actual values
                reasoning = [
                    r.format(**inputs_dict) for r in rule['reasoning']
                ]

                next_steps = [
                    s.format(**inputs_dict) for s in rule['next_steps']
                ]

                return DecisionResult(
                    recommended_model=rule['recommendation'],
                    confidence=rule['confidence'],
                    reasoning=reasoning,
                    next_steps=next_steps,
                    alternative_models=rule.get('alternatives', [])
                )

        # Should never reach here if rules include a default
        raise ValueError("No matching rule found and no default specified")

    def _evaluate_conditions(
        self,
        conditions: Dict[str, Any],
        inputs: Dict[str, Any]
    ) -> bool:
        """
        Evaluate rule conditions against inputs.

        Args:
            conditions: Rule conditions (from YAML)
            inputs: Actual input values

        Returns:
            True if all conditions met
        """
        # Default condition always matches
        if conditions.get('default'):
            return True

        for key, condition in conditions.items():
            if key == 'default':
                continue

            if key not in inputs:
                return False

            value = inputs[key]

            # Handle comparison operators in condition string
            if isinstance(condition, str):
                if not self._evaluate_comparison(value, condition):
                    return False
            # Handle direct equality
            else:
                if value != condition:
                    return False

        return True

    def _evaluate_comparison(self, value: Any, condition: str) -> bool:
        """
        Evaluate comparison condition (e.g., ">= 15", "== 0").

        Args:
            value: Actual value
            condition: Comparison string

        Returns:
            True if condition met
        """
        condition = condition.strip()

        # Extract operator and threshold
        if condition.startswith('>='):
            threshold = float(condition[2:].strip())
            return value >= threshold
        elif condition.startswith('<='):
            threshold = float(condition[2:].strip())
            return value <= threshold
        elif condition.startswith('>'):
            threshold = float(condition[1:].strip())
            return value > threshold
        elif condition.startswith('<'):
            threshold = float(condition[1:].strip())
            return value < threshold
        elif condition.startswith('=='):
            threshold = condition[2:].strip()
            # Try numeric comparison
            try:
                return value == float(threshold)
            except ValueError:
                # Fall back to string comparison
                return str(value) == threshold
        else:
            # Direct equality
            return str(value) == condition
