"""
Data cleaning rules.
Provides functions for normalizing common data types.
"""

import re
from typing import Optional


def normalize_email(email: Optional[str]) -> Optional[str]:
    """
    Normalize email address.

    - Lowercase
    - Strip whitespace
    - Validate format

    Args:
        email: Raw email string

    Returns:
        Normalized email or None if invalid

    Examples:
        >>> normalize_email("  USER@EXAMPLE.COM  ")
        'user@example.com'
        >>> normalize_email("invalid-email")
        None
    """
    if not email:
        return None

    email = email.strip().lower()

    # Validate format
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        return None

    return email


def clean_phone(phone: Optional[str]) -> Optional[str]:
    """
    Clean phone number to digits only.

    Args:
        phone: Raw phone string (e.g., "(555) 123-4567")

    Returns:
        Digits only (e.g., "5551234567") or None if invalid

    Examples:
        >>> clean_phone("(555) 123-4567")
        '5551234567'
        >>> clean_phone("+1-555-123-4567")
        '15551234567'
        >>> clean_phone("invalid")
        None
    """
    if not phone:
        return None

    # Strip all non-digits
    digits = re.sub(r'[^0-9]', '', phone)

    # US numbers should be 10 or 11 digits (with optional country code)
    if len(digits) in (10, 11):
        return digits

    return None


def map_country_code(country: Optional[str]) -> Optional[str]:
    """
    Map country name to ISO 3166-1 alpha-3 code.

    Args:
        country: Country name or code (e.g., "US", "usa", "United States")

    Returns:
        ISO alpha-3 code (e.g., "USA") or None if invalid

    Examples:
        >>> map_country_code("United States")
        'USA'
        >>> map_country_code("uk")
        'GBR'
        >>> map_country_code("CA")
        'CAN'
    """
    if not country:
        return None

    country = country.strip().lower()

    # Common country mappings
    mapping = {
        # United States
        'us': 'USA',
        'usa': 'USA',
        'united states': 'USA',
        'united states of america': 'USA',
        'america': 'USA',
        # United Kingdom
        'uk': 'GBR',
        'gb': 'GBR',
        'gbr': 'GBR',
        'united kingdom': 'GBR',
        'great britain': 'GBR',
        'england': 'GBR',
        # Canada
        'ca': 'CAN',
        'can': 'CAN',
        'canada': 'CAN',
        # Australia
        'au': 'AUS',
        'aus': 'AUS',
        'australia': 'AUS',
        # Germany
        'de': 'DEU',
        'deu': 'DEU',
        'germany': 'DEU',
        'deutschland': 'DEU',
        # France
        'fr': 'FRA',
        'fra': 'FRA',
        'france': 'FRA',
        # Spain
        'es': 'ESP',
        'esp': 'ESP',
        'spain': 'ESP',
        'españa': 'ESP',
        # Italy
        'it': 'ITA',
        'ita': 'ITA',
        'italy': 'ITA',
        'italia': 'ITA',
        # Mexico
        'mx': 'MEX',
        'mex': 'MEX',
        'mexico': 'MEX',
        # Brazil
        'br': 'BRA',
        'bra': 'BRA',
        'brazil': 'BRA',
        'brasil': 'BRA',
        # India
        'in': 'IND',
        'ind': 'IND',
        'india': 'IND',
        # China
        'cn': 'CHN',
        'chn': 'CHN',
        'china': 'CHN',
        # Japan
        'jp': 'JPN',
        'jpn': 'JPN',
        'japan': 'JPN',
    }

    # Try exact match first
    if country in mapping:
        return mapping[country]

    # Fallback: return first 3 uppercase chars if looks like a code
    if len(country) == 3 and country.isalpha():
        return country.upper()

    return None


def normalize_currency(currency: Optional[str]) -> Optional[str]:
    """
    Normalize currency code to ISO 4217 format.

    Args:
        currency: Currency code (e.g., "usd", "USD", "dollar")

    Returns:
        ISO 4217 code (e.g., "USD") or None if invalid

    Examples:
        >>> normalize_currency("usd")
        'USD'
        >>> normalize_currency("dollar")
        'USD'
        >>> normalize_currency("€")
        'EUR'
    """
    if not currency:
        return None

    currency = currency.strip().lower()

    # Common currency mappings
    mapping = {
        'usd': 'USD',
        'dollar': 'USD',
        'dollars': 'USD',
        'us dollar': 'USD',
        '$': 'USD',
        'eur': 'EUR',
        'euro': 'EUR',
        'euros': 'EUR',
        '€': 'EUR',
        'gbp': 'GBP',
        'pound': 'GBP',
        'pounds': 'GBP',
        'british pound': 'GBP',
        '£': 'GBP',
        'cad': 'CAD',
        'canadian dollar': 'CAD',
        'jpy': 'JPY',
        'yen': 'JPY',
        '¥': 'JPY',
        'aud': 'AUD',
        'australian dollar': 'AUD',
        'inr': 'INR',
        'rupee': 'INR',
        'rupees': 'INR',
        '₹': 'INR',
    }

    # Try exact match first
    if currency in mapping:
        return mapping[currency]

    # Fallback: return uppercase if looks like ISO code
    if len(currency) == 3 and currency.isalpha():
        return currency.upper()

    return None


def clean_company_name(company: Optional[str]) -> Optional[str]:
    """
    Clean and normalize company names.

    - Strip whitespace
    - Remove common suffixes in consistent format
    - Title case

    Args:
        company: Raw company name

    Returns:
        Cleaned company name or None if invalid

    Examples:
        >>> clean_company_name("  acme corp.  ")
        'Acme Corp.'
        >>> clean_company_name("ACME CORPORATION")
        'Acme Corporation'
    """
    if not company:
        return None

    # Strip whitespace and normalize spaces
    company = re.sub(r'\s+', ' ', company.strip())

    if not company:
        return None

    # Title case (but preserve all-caps acronyms of 2-4 letters)
    words = company.split()
    cleaned_words = []

    for word in words:
        # Keep short all-caps words (likely acronyms)
        if len(word) <= 4 and word.isupper():
            cleaned_words.append(word)
        else:
            cleaned_words.append(word.capitalize())

    return ' '.join(cleaned_words)
