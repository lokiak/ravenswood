"""
Mapping Assistant AI Agent.
Suggests field mappings between schemas.
"""

from typing import Any, Dict, List
import json

from ravenswood.ai_agents.base_agent import BaseAIAgent


class MappingAssistant(BaseAIAgent):
    """
    AI agent that suggests field mappings between schemas.

    Features:
    - Analyzes source and target schemas
    - Suggests field mappings based on names and types
    - Recommends transformations
    - Generates mapping SQL
    """

    def get_base_system_prompt(self) -> str:
        """Get system prompt for mapping assistance."""
        return """You are a data integration expert. Your job is to suggest field mappings
between source and target schemas.

For each mapping, consider:
1. Field name similarity
2. Data type compatibility
3. Required transformations
4. Confidence level

Output format should be JSON array:
[
  {
    "source_field": "firstname",
    "target_field": "full_name",
    "transform": "CONCAT(firstname, ' ', lastname)",
    "confidence": 0.95,
    "notes": "Combining first and last name"
  }
]
"""

    def process(self, input_data: Any) -> List[Dict[str, Any]]:
        """
        Process input and suggest mappings.

        Args:
            input_data: Dict with 'source' and 'target' schemas

        Returns:
            List of suggested mappings
        """
        if isinstance(input_data, dict):
            return self.suggest_mappings(
                source=input_data.get('source'),
                target=input_data.get('target')
            )
        else:
            raise ValueError(f"Unsupported input type: {type(input_data)}")

    def suggest_mappings(self, source: str, target: str) -> List[Dict[str, Any]]:
        """
        Suggest mappings between source and target schemas.

        Args:
            source: Source schema/table name
            target: Target schema/table name

        Returns:
            List of mapping suggestions
        """
        # This is a stub implementation
        # In real implementation, would fetch schemas from database
        # For now, return placeholder
        return [
            {
                "source_field": "example_source",
                "target_field": "example_target",
                "transform": "source_field",
                "confidence": 0.8,
                "notes": "Placeholder mapping - implement schema fetching"
            }
        ]

    def generate_mapping_sql(
        self,
        mappings: List[Dict[str, Any]],
        source_table: str,
        target_table: str
    ) -> str:
        """
        Generate SQL for field mappings.

        Args:
            mappings: List of mapping dicts
            source_table: Source table name
            target_table: Target table name

        Returns:
            SQL INSERT/SELECT statement
        """
        # Build column list and transformations
        target_cols = []
        select_exprs = []

        for mapping in mappings:
            target_cols.append(mapping['target_field'])
            select_exprs.append(f"{mapping['transform']} as {mapping['target_field']}")

        sql = f"""-- Auto-generated mapping from {source_table} to {target_table}

INSERT INTO {target_table} (
    {', '.join(['\\n    ' + col for col in target_cols])}
)
SELECT
    {', '.join(['\\n    ' + expr for expr in select_exprs])}
FROM {source_table};
"""

        return sql
