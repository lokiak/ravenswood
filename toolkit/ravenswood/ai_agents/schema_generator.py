"""
Schema Generator AI Agent.
Analyzes sample data and generates database schemas with quality checks.
"""

import pandas as pd
from pathlib import Path
from typing import Any, Dict, List
import json

from ravenswood.ai_agents.base_agent import BaseAIAgent


class SchemaGenerator(BaseAIAgent):
    """
    AI agent that analyzes sample data and generates database schemas.

    Features:
    - Analyzes CSV, JSON, or DataFrame samples
    - Detects column types and constraints
    - Suggests primary keys and indexes
    - Generates quality check definitions
    - Creates CREATE TABLE SQL
    """

    def get_base_system_prompt(self) -> str:
        """Get system prompt for schema generation."""
        return """You are a database schema design expert. Your job is to analyze sample data
and generate optimal database schemas.

When analyzing data:
1. Infer appropriate data types (VARCHAR, INT, TIMESTAMP, BOOLEAN, etc.)
2. Identify potential primary keys
3. Suggest indexes for frequently queried columns
4. Recommend NOT NULL constraints for important fields
5. Suggest data quality checks (uniqueness, completeness, validity)

Output format should be JSON with:
{
  "table_name": "table_name",
  "columns": [
    {"name": "column_name", "type": "data_type", "nullable": true/false, "primary_key": true/false}
  ],
  "indexes": ["column1", "column2"],
  "quality_checks": [
    {"type": "uniqueness|completeness|validity", "column": "column_name", "params": {...}}
  ]
}
"""

    def process(self, input_data: Any) -> Dict[str, Any]:
        """
        Process input data and generate schema.

        Args:
            input_data: DataFrame or dict with sample data

        Returns:
            Schema definition dict
        """
        # Convert to DataFrame if needed
        if isinstance(input_data, dict):
            df = pd.DataFrame(input_data)
        elif isinstance(input_data, pd.DataFrame):
            df = input_data
        else:
            raise ValueError(f"Unsupported input type: {type(input_data)}")

        return self.analyze_dataframe(df)

    def analyze_file(self, file_path: str) -> Dict[str, Any]:
        """
        Analyze a data file and generate schema.

        Args:
            file_path: Path to CSV or JSON file

        Returns:
            Schema definition with SQL
        """
        file_path = Path(file_path)

        # Load data based on file type
        if file_path.suffix == '.csv':
            df = pd.read_csv(file_path, nrows=1000)  # Sample first 1000 rows
        elif file_path.suffix == '.json':
            df = pd.read_json(file_path, lines=file_path.read_text().count('\n') > 0)
            df = df.head(1000)
        else:
            raise ValueError(f"Unsupported file type: {file_path.suffix}")

        # Generate schema
        schema = self.analyze_dataframe(df)

        # Generate SQL
        schema['sql'] = self._generate_create_table_sql(schema)

        return schema

    def analyze_dataframe(self, df: pd.DataFrame, table_name: str = None) -> Dict[str, Any]:
        """
        Analyze DataFrame and generate schema definition.

        Args:
            df: pandas DataFrame to analyze
            table_name: Optional table name (inferred if not provided)

        Returns:
            Schema definition dict
        """
        # Get sample data for AI analysis
        sample_data = self._prepare_sample(df)

        # Create prompt
        messages = [
            {"role": "system", "content": self.get_base_system_prompt()},
            {"role": "user", "content": f"""Analyze this sample data and generate a database schema.

Sample data (first 5 rows):
{json.dumps(sample_data, indent=2, default=str)}

Detected dtypes:
{df.dtypes.to_dict()}

Provide the schema definition in JSON format."""}
        ]

        # Get AI response
        response = self._chat_completion(messages, temperature=0.3)

        # Parse JSON response
        schema = self.parse_json_response(response)

        if not schema:
            raise ValueError("Failed to parse schema from AI response")

        # Infer table name if not provided
        if not table_name and 'table_name' not in schema:
            schema['table_name'] = 'generated_table'

        return schema

    def _prepare_sample(self, df: pd.DataFrame, n_rows: int = 5) -> List[Dict]:
        """
        Prepare sample data for AI analysis.

        Args:
            df: DataFrame to sample
            n_rows: Number of rows to include

        Returns:
            List of row dicts
        """
        sample = df.head(n_rows)
        return sample.to_dict('records')

    def _generate_create_table_sql(self, schema: Dict[str, Any]) -> str:
        """
        Generate CREATE TABLE SQL from schema definition.

        Args:
            schema: Schema definition dict

        Returns:
            CREATE TABLE SQL statement
        """
        table_name = schema['table_name']
        columns = schema['columns']

        # Build column definitions
        column_defs = []
        primary_keys = []

        for col in columns:
            col_def = f"    {col['name']} {col['type']}"

            if not col.get('nullable', True):
                col_def += " NOT NULL"

            if col.get('primary_key', False):
                primary_keys.append(col['name'])

            column_defs.append(col_def)

        # Add primary key constraint
        if primary_keys:
            pk_constraint = f"    PRIMARY KEY ({', '.join(primary_keys)})"
            column_defs.append(pk_constraint)

        # Build full SQL
        sql = f"""-- Auto-generated schema for {table_name}
-- Generated by Ravenswood AI Schema Generator

CREATE TABLE IF NOT EXISTS {table_name} (
{','.join(['\\n' + col for col in column_defs])}
);
"""

        # Add indexes
        if 'indexes' in schema and schema['indexes']:
            sql += "\n-- Suggested indexes\n"
            for idx_col in schema['indexes']:
                idx_name = f"idx_{table_name}_{idx_col}"
                sql += f"CREATE INDEX IF NOT EXISTS {idx_name} ON {table_name}({idx_col});\n"

        # Add quality check comments
        if 'quality_checks' in schema and schema['quality_checks']:
            sql += "\n-- Suggested quality checks:\n"
            for check in schema['quality_checks']:
                sql += f"-- - {check['type']} on {check.get('column', 'table')}\n"

        return sql
