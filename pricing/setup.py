"""
Setup configuration for Ravenswood Pricing Calculator.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text() if readme_file.exists() else ""

setup(
    name="ravenswood-pricing",
    version="1.0.0",
    author="Loki",
    author_email="loki@ravenswood.data",
    description="AI-assisted solo freelance pricing calculator for data engineering projects",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/ravenswood-pricing",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Office/Business :: Financial",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.11",
    install_requires=[
        "pyyaml>=6.0",
        "click>=8.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0",
            "pytest-cov>=4.0",
            "black>=23.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "ravenswood-pricing=pricing.cli:cli",
        ],
    },
    include_package_data=True,
    package_data={
        "pricing": [
            "config/*.yaml",
        ],
    },
)
