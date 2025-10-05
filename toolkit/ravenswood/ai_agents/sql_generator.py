"""
SQL Generator AI Agent.
Generates SQL from natural language descriptions.
"""

from typing import Any, Dict, List, Optional
import json

from ravenswood.ai_agents.base_agent import BaseAIAgent


class SQLGenerator(BaseAIAgent):
    """
    AI agent that generates SQL from natural language.

    Features:
    - Converts natural language to SQL
    - Supports multiple database dialects
    - Can reference available tables/columns
    - Generates optimized queries
    """

    def __init__(
        self,
        api_key: str,
        model: str = "gpt-4",
        database_type: str = "postgres"
    ):
        """
        Initialize SQL generator.

        Args:
            api_key: OpenAI API key
            model: Model to use
            database_type: Target database type (postgres, mysql, etc.)
        """
        super().__init__(api_key, model)
        self.database_type = database_type

    def get_base_system_prompt(self) -> str:
        """Get system prompt for SQL generation."""
        return f"""You are an expert SQL developer specializing in {self.database_type}.
Your job is to convert natural language descriptions into efficient, correct SQL queries.

Guidelines:
1. Write clean, readable SQL with proper indentation
2. Use appropriate {self.database_type} syntax and functions
3. Add comments to explain complex logic
4. Use CTEs (WITH clauses) for complex queries
5. Follow best practices for performance

Output ONLY the SQL query, wrapped in ```sql code blocks."""

    def process(self, input_data: Any) -> str:
        """
        Process natural language input and generate SQL.

        Args:
            input_data: Natural language description

        Returns:
            Generated SQL query
        """
        if isinstance(input_data, str):
            return self.generate(input_data)
        elif isinstance(input_data, dict):
            return self.generate(
                prompt=input_data['prompt'],
                available_tables=input_data.get('available_tables'),
                context=input_data.get('context')
            )
        else:
            raise ValueError(f"Unsupported input type: {type(input_data)}")

    def generate(
        self,
        prompt: str,
        available_tables: Optional[List[str]] = None,
        context: Optional[str] = None,
        database_type: Optional[str] = None
    ) -> str:
        """
        Generate SQL from natural language prompt.

        Args:
            prompt: Natural language description
            available_tables: List of available table names
            context: Additional context (schemas, sample data, etc.)
            database_type: Override default database type

        Returns:
            Generated SQL query
        """
        db_type = database_type or self.database_type

        # Build user message
        user_message = f"Generate SQL for: {prompt}"

        if available_tables:
            user_message += f"\n\nAvailable tables: {', '.join(available_tables)}"

        if context:
            user_message += f"\n\nContext:\n{context}"

        user_message += f"\n\nTarget database: {db_type}"

        # Create messages
        messages = [
            {"role": "system", "content": self.get_base_system_prompt()},
            {"role": "user", "content": user_message}
        ]

        # Get AI response
        response = self._chat_completion(messages, temperature=0.2)

        # Extract SQL from code block
        sql = self.extract_code_block(response, language="sql")

        if not sql:
            # Response might not have code block, try entire response
            sql = response.strip()

        return sql

    def generate_from_dataframe(
        self,
        prompt: str,
        df,
        table_name: str = "data"
    ) -> str:
        """
        Generate SQL based on DataFrame structure.

        Args:
            prompt: Natural language description
            df: pandas DataFrame
            table_name: Name to use for the table

        Returns:
            Generated SQL query
        """
        # Get DataFrame schema
        schema_info = f"Table: {table_name}\nColumns: {', '.join(df.columns)}\nTypes: {df.dtypes.to_dict()}"

        return self.generate(
            prompt=prompt,
            available_tables=[table_name],
            context=schema_info
        )

    def explain_sql(self, sql: str) -> str:
        """
        Generate natural language explanation of SQL query.

        Args:
            sql: SQL query to explain

        Returns:
            Natural language explanation
        """
        messages = [
            {
                "role": "system",
                "content": "You are an SQL expert. Explain SQL queries in clear, simple language."
            },
            {
                "role": "user",
                "content": f"Explain what this SQL query does:\n\n```sql\n{sql}\n```"
            }
        ]

        return self._chat_completion(messages, temperature=0.3)

    def optimize_sql(self, sql: str) -> Dict[str, str]:
        """
        Suggest optimizations for SQL query.

        Args:
            sql: SQL query to optimize

        Returns:
            Dict with 'optimized_sql' and 'explanation'
        """
        messages = [
            {
                "role": "system",
                "content": f"""You are a {self.database_type} performance expert.
Analyze SQL queries and suggest optimizations.

Return JSON with:
{{
  "optimized_sql": "optimized query",
  "changes": ["list of changes made"],
  "explanation": "why these optimizations help"
}}"""
            },
            {
                "role": "user",
                "content": f"Optimize this SQL query:\n\n```sql\n{sql}\n```"
            }
        ]

        response = self._chat_completion(messages, temperature=0.2)
        result = self.parse_json_response(response)

        if not result:
            raise ValueError("Failed to parse optimization response")

        return result
