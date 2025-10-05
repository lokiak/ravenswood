"""
Ravenswood BI Toolkit

A framework for building tool-agnostic ETL data pipelines with AI assistance.
"""

__version__ = "0.1.0"

# Expose main classes for easy imports
from ravenswood.pipeline.core import Pipeline
from ravenswood.connectors.base import BaseConnector

__all__ = ['Pipeline', 'BaseConnector', '__version__']
