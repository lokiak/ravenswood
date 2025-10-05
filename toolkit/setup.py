"""
Setup configuration for Ravenswood BI Toolkit.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text() if readme_file.exists() else ""

setup(
    name="ravenswood-toolkit",
    version="0.1.0",
    author="Loki",
    author_email="loki@ravenswood.data",
    description="Tool-agnostic ETL data pipelines with AI assistance",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/ravenswood-toolkit",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Database",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.11",
    install_requires=[
        "pandas>=2.0.0",
        "pyyaml>=6.0",
        "click>=8.0",
        "requests>=2.28",
        "python-dotenv>=1.0",
        "openai>=1.0.0",  # For AI agents
        "sqlalchemy>=2.0.0",
        "structlog>=23.0",  # For logging
        "colorama>=0.4.6",  # For colored logging
    ],
    extras_require={
        "postgres": [
            "psycopg2-binary>=2.9",
        ],
        "bigquery": [
            "google-cloud-bigquery>=3.0",
        ],
        "snowflake": [
            "snowflake-connector-python>=3.0",
        ],
        "all": [
            "psycopg2-binary>=2.9",
            "google-cloud-bigquery>=3.0",
            "snowflake-connector-python>=3.0",
        ],
        "dev": [
            "pytest>=7.0",
            "pytest-cov>=4.0",
            "black>=23.0",
            "flake8>=6.0",
            "mypy>=1.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "ravenswood=ravenswood.cli.main:cli",
        ],
    },
    include_package_data=True,
    package_data={
        "ravenswood": [
            "config/*.yaml.template",
        ],
    },
)
