"""
Data Cleaner AI Agent.
Analyzes data quality issues and suggests fixes.
"""

import pandas as pd
from pathlib import Path
from typing import Any, Dict, List
import json

from ravenswood.ai_agents.base_agent import BaseAIAgent


class CleanerAgent(BaseAIAgent):
    """
    AI agent that analyzes data quality issues and generates fixes.

    Features:
    - Detects invalid formats (emails, phones, dates)
    - Finds inconsistent values
    - Identifies null/missing patterns
    - Suggests SQL fixes
    - Estimates fix impact
    """

    def get_base_system_prompt(self) -> str:
        """Get system prompt for data cleaning."""
        return """You are a data quality expert. Your job is to analyze data and identify
quality issues, then suggest SQL fixes.

Common issues to look for:
1. **Invalid formats**: emails without @, phones with inconsistent formatting
2. **Inconsistent values**: "US" vs "USA" vs "United States"
3. **Missing data**: nulls, empty strings, "N/A", "null" text
4. **Outliers**: values outside expected ranges
5. **Duplicates**: multiple rows with same key

For each issue found, provide:
- Column name
- Issue type
- Number of affected rows
- Example values (2-3)
- Suggested SQL fix
- Whether it's auto-fixable

Output format should be JSON array:
[
  {
    "column": "email",
    "issue": "invalid_format",
    "affected_rows": 234,
    "examples": ["notanemail", "test@"],
    "suggested_fix": "UPDATE ... SET email = LOWER(TRIM(email)) WHERE email ~ 'regex';",
    "auto_fixable": true
  }
]
"""

    def process(self, input_data: Any) -> List[Dict[str, Any]]:
        """
        Process input data and identify quality issues.

        Args:
            input_data: DataFrame or dict with data

        Returns:
            List of identified issues
        """
        # Convert to DataFrame if needed
        if isinstance(input_data, dict):
            df = pd.DataFrame(input_data)
        elif isinstance(input_data, pd.DataFrame):
            df = input_data
        else:
            raise ValueError(f"Unsupported input type: {type(input_data)}")

        return self.analyze_dataframe(df)

    def analyze_file(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Analyze a data file for quality issues.

        Args:
            file_path: Path to CSV or JSON file

        Returns:
            List of identified issues
        """
        file_path = Path(file_path)

        # Load data
        if file_path.suffix == '.csv':
            df = pd.read_csv(file_path)
        elif file_path.suffix == '.json':
            df = pd.read_json(file_path, lines=file_path.read_text().count('\n') > 0)
        else:
            raise ValueError(f"Unsupported file type: {file_path.suffix}")

        return self.analyze_dataframe(df)

    def analyze_table(self, table_name: str) -> List[Dict[str, Any]]:
        """
        Analyze a database table for quality issues.

        Args:
            table_name: Name of table to analyze

        Returns:
            List of identified issues
        """
        # Import here to avoid circular dependency
        from ravenswood.utils.db import query_to_df

        # Query sample of data
        sql = f"SELECT * FROM {table_name} LIMIT 1000"
        df = query_to_df(sql)

        return self.analyze_dataframe(df, table_name=table_name)

    def analyze_dataframe(
        self,
        df: pd.DataFrame,
        table_name: str = None
    ) -> List[Dict[str, Any]]:
        """
        Analyze DataFrame for data quality issues.

        Args:
            df: pandas DataFrame to analyze
            table_name: Optional table name for SQL generation

        Returns:
            List of issue dicts
        """
        # Prepare data summary for AI
        data_summary = self._prepare_data_summary(df)

        # Create prompt
        messages = [
            {"role": "system", "content": self.get_base_system_prompt()},
            {"role": "user", "content": f"""Analyze this dataset for data quality issues.

Dataset: {table_name or 'unknown'}
Total rows: {len(df):,}

Column summary:
{json.dumps(data_summary, indent=2, default=str)}

Sample data (first 5 rows):
{df.head(5).to_dict('records')}

Identify all data quality issues and provide suggested fixes in JSON array format."""}
        ]

        # Get AI response
        response = self._chat_completion(messages, temperature=0.3, max_tokens=2000)

        # Parse JSON response
        issues = self.parse_json_response(response)

        if not isinstance(issues, list):
            # Try to extract from outer object
            if isinstance(issues, dict) and 'issues' in issues:
                issues = issues['issues']
            else:
                raise ValueError("Failed to parse issues from AI response")

        return issues

    def _prepare_data_summary(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Prepare data summary for AI analysis.

        Args:
            df: DataFrame to summarize

        Returns:
            Summary dict
        """
        summary = {}

        for col in df.columns:
            col_summary = {
                'type': str(df[col].dtype),
                'null_count': int(df[col].isnull().sum()),
                'null_pct': round(df[col].isnull().sum() / len(df) * 100, 2),
                'unique_count': int(df[col].nunique()),
                'sample_values': df[col].dropna().head(5).tolist()
            }

            # Add numeric stats if applicable
            if pd.api.types.is_numeric_dtype(df[col]):
                col_summary.update({
                    'min': float(df[col].min()) if not df[col].isnull().all() else None,
                    'max': float(df[col].max()) if not df[col].isnull().all() else None,
                    'mean': float(df[col].mean()) if not df[col].isnull().all() else None
                })

            summary[col] = col_summary

        return summary

    def apply_fix(self, issue: Dict[str, Any]):
        """
        Apply a suggested fix to the database.

        Args:
            issue: Issue dict with 'suggested_fix' SQL

        Note:
            This is a stub - actual implementation would execute the SQL
        """
        if not issue.get('auto_fixable', False):
            raise ValueError("Issue is not auto-fixable")

        # Import here to avoid circular dependency
        from ravenswood.utils.db import execute_sql

        sql = issue['suggested_fix']

        # Execute fix
        execute_sql(sql)
