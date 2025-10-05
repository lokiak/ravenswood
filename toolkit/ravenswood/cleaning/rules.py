"""
Data cleaning rules.
Standardized transformations applied to data.
"""

import re
from typing import Optional, Dict, Any
from datetime import datetime
import pytz

from ravenswood.utils.logging import get_logger

logger = get_logger(__name__)


class CleaningRules:
    """Collection of data cleaning rules."""
    
    # ISO 3166-1 country code mappings
    COUNTRY_CODES = {
        'us': 'USA', 'usa': 'USA', 'united states': 'USA', 'united states of america': 'USA',
        'uk': 'GBR', 'gb': 'GBR', 'united kingdom': 'GBR', 'great britain': 'GBR',
        'ca': 'CAN', 'canada': 'CAN',
        'au