"""
Configuration loading utilities.
Loads YAML configs with environment variable substitution.
"""

import os
import re
from pathlib import Path
from typing import Any, Dict

import yaml
from dotenv import load_dotenv

from ravenswood.utils.logging import get_logger

logger = get_logger(__name__)

# Load environment variables
load_dotenv()


def expand_env_vars(value: Any) -> Any:
    """
    Recursively expand ${VAR} patterns in config values.
    
    Args:
        value: Config value (string, dict, list, etc.)
        
    Returns:
        Value with env vars expanded
    """
    if isinstance(value, str):
        # Pattern: ${VAR_NAME} or ${VAR_NAME:-default}
        pattern = r'\$\{([^}:]+)(?::[-]([^}]*))?\}'
        
        def replacer(match):
            var_name = match.group(1)
            default = match.group(2)
            return os.getenv(var_name, default or '')
        
        return re.sub(pattern, replacer, value)
    
    elif isinstance(value, dict):
        return {k: expand_env_vars(v) for k, v in value.items()}
    
    elif isinstance(value, list):
        return [expand_env_vars(item) for item in value]
    
    else:
        return value


def load_yaml_config(filepath: str) -> Dict[str, Any]:
    """
    Load YAML config file with env var expansion.
    
    Args:
        filepath: Path to YAML file
        
    Returns:
        Config dict
    """
    path = Path(filepath)
    
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {filepath}")
    
    logger.info(f"Loading config: {filepath}")
    
    with open(path, 'r') as f:
        raw_config = yaml.safe_load(f)
    
    # Expand environment variables
    config = expand_env_vars(raw_config)
    
    logger.debug(f"Loaded config with {len(config)} top-level keys")
    return config


def load_sources_config() -> Dict[str, Any]:
    """
    Load data sources configuration.
    
    Returns:
        Sources config dict
    """
    return load_yaml_config('config/sources.yaml')


def load_quality_config() -> Dict[str, Any]:
    """
    Load quality tests configuration.
    
    Returns:
        Quality config dict
    """
    return load_yaml_config('config/quality_tests.yaml')


def get_enabled_sources(sources_config: Dict[str, Any]) -> list:
    """
    Get list of enabled sources.
    
    Args:
        sources_config: Sources configuration
        
    Returns:
        List of enabled source configs
    """
    all_sources = sources_config.get('sources', [])
    enabled = [s for s in all_sources if s.get('enabled', False)]
    
    logger.info(f"Found {len(enabled)} enabled sources (of {len(all_sources)} total)")
    return enabled


def validate_source_config(source_config: Dict[str, Any]) -> bool:
    """
    Validate a source configuration.
    
    Args:
        source_config: Source config dict
        
    Returns:
        True if valid
        
    Raises:
        ValueError: If config is invalid
    """
    required_fields = ['name', 'type', 'config']
    
    for field in required_fields:
        if field not in source_config:
            raise ValueError(f"Source config missing required field: {field}")
    
    # Type-specific validation
    source_type = source_config['type']
    config = source_config['config']
    
    if source_type == 'api':
        if 'api_key' not in config or not config['api_key']:
            logger.warning(f"Source {source_config['name']} has no API key configured")
            return False
    
    elif source_type == 'sheets':
        if 'credentials_path' not in config:
            raise ValueError(f"Google Sheets source missing credentials_path")
    
    elif source_type == 'csv':
        if 'directory' not in config:
            raise ValueError(f"CSV source missing directory")
    
    return True


def get_config_value(key: str, default: Any = None) -> Any:
    """
    Get configuration value from environment.
    
    Args:
        key: Config key
        default: Default value if not found
        
    Returns:
        Config value
    """
    return os.getenv(key, default)


def get_timezone() -> str:
    """
    Get configured timezone.
    
    Returns:
        Timezone string (e.g., 'America/Chicago')
    """
    return get_config_value('TIMEZONE', 'America/Chicago')


def is_demo_mode() -> bool:
    """
    Check if running in demo mode.
    
    Returns:
        True if demo mode enabled
    """
    return get_config_value('DEMO_MODE', '').lower() in ('true', '1', 'yes')


def get_initial_lookback_days() -> int:
    """
    Get initial data lookback period.
    
    Returns:
        Number of days
    """
    return int(get_config_value('INITIAL_LOOKBACK_DAYS', '90'))


if __name__ == '__main__':
    # Test config loading
    print("Testing config loading...\n")
    
    try:
        sources = load_sources_config()
        print(f"✓ Loaded sources config with {len(sources.get('sources', []))} sources")
        
        enabled = get_enabled_sources(sources)
        for source in enabled:
            print(f"  - {source['name']} ({source['type']})")
        
        print()
        
        quality = load_quality_config()
        print(f"✓ Loaded quality config")
        print(f"  - Tier-0 tables: {len(quality.get('tier_0_tables', []))}")
        print(f"  - Tier-1 tables: {len(quality.get('tier_1_tables', []))}")
        
        print()
        print(f"Timezone: {get_timezone()}")
        print(f"Demo mode: {is_demo_mode()}")
        print(f"Lookback days: {get_initial_lookback_days()}")
        
    except Exception as e:
        print(f"✗ Error: {e}")
