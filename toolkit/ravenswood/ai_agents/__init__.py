"""
AI Agents for ETL assistance.

Available agents:
- SchemaGenerator: Generate database schemas from sample data
- CleanerAgent: Analyze and fix data quality issues
- SQLGenerator: Generate SQL from natural language
- MappingAssistant: Suggest field mappings between schemas
"""

from ravenswood.ai_agents.base_agent import BaseAIAgent
from ravenswood.ai_agents.schema_generator import SchemaGenerator
from ravenswood.ai_agents.cleaner_agent import CleanerAgent
from ravenswood.ai_agents.sql_generator import SQLGenerator
from ravenswood.ai_agents.mapping_assistant import MappingAssistant

__all__ = [
    'BaseAIAgent',
    'SchemaGenerator',
    'CleanerAgent',
    'SQLGenerator',
    'MappingAssistant',
]
