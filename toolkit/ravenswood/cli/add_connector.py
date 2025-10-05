"""
Add connector helper.
Adds new data source connectors to project configuration.
"""

import click
import yaml
from pathlib import Path
from typing import Optional


def add_connector_to_config(connector_type: str, name: Optional[str] = None, interactive: bool = True):
    """
    Add a new connector to config/sources.yaml.

    Args:
        connector_type: Type of connector (hubspot, stripe, etc.)
        name: Custom name for the connector
        interactive: Whether to prompt for configuration
    """
    config_path = Path("config/sources.yaml")

    if not config_path.exists():
        click.echo(f"Error: {config_path} not found. Are you in a Ravenswood project directory?", err=True)
        raise click.Abort()

    # Load existing config
    with open(config_path) as f:
        config = yaml.safe_load(f) or {'sources': []}

    # Get connector configuration
    connector_config = _get_connector_config(connector_type, name, interactive)

    # Add to sources
    config['sources'].append(connector_config)

    # Write back
    with open(config_path, 'w') as f:
        yaml.dump(config, f, default_flow_style=False, sort_keys=False)


def _get_connector_config(connector_type: str, name: Optional[str], interactive: bool) -> dict:
    """Generate connector configuration based on type."""

    # Default name
    if not name:
        name = connector_type

    if connector_type == 'hubspot':
        return {
            'name': name,
            'enabled': True,
            'type': 'api',
            'connector': 'hubspot',
            'config': {
                'api_key': '${HUBSPOT_API_KEY}',
                'endpoints': ['deals', 'contacts', 'companies']
            }
        }

    elif connector_type == 'stripe':
        return {
            'name': name,
            'enabled': True,
            'type': 'api',
            'connector': 'stripe',
            'config': {
                'api_key': '${STRIPE_API_KEY}',
                'endpoints': ['charges', 'customers', 'subscriptions']
            }
        }

    elif connector_type == 'salesforce':
        return {
            'name': name,
            'enabled': True,
            'type': 'api',
            'connector': 'salesforce',
            'config': {
                'username': '${SALESFORCE_USERNAME}',
                'password': '${SALESFORCE_PASSWORD}',
                'security_token': '${SALESFORCE_SECURITY_TOKEN}',
                'objects': ['Account', 'Contact', 'Opportunity']
            }
        }

    elif connector_type == 'google-sheets':
        return {
            'name': name,
            'enabled': True,
            'type': 'api',
            'connector': 'google_sheets',
            'config': {
                'credentials_path': '${GOOGLE_CREDENTIALS_PATH}',
                'spreadsheet_id': 'YOUR_SPREADSHEET_ID',
                'sheets': ['Sheet1']
            }
        }

    elif connector_type == 'csv':
        directory = click.prompt('CSV directory path', default='./data/uploads')
        return {
            'name': name,
            'enabled': True,
            'type': 'csv',
            'connector': 'csv',
            'config': {
                'directory': directory,
                'file_pattern': '*.csv'
            }
        }

    elif connector_type == 'custom':
        if not name:
            name = click.prompt('Connector name')

        base_url = click.prompt('Base URL', default='https://api.example.com')
        api_key_var = click.prompt('API key environment variable', default=f'{name.upper()}_API_KEY')

        return {
            'name': name,
            'enabled': True,
            'type': 'api',
            'connector': 'custom',
            'config': {
                'base_url': base_url,
                'api_key': f'${{{api_key_var}}}',
                'endpoints': []
            }
        }

    else:
        # Generic fallback
        return {
            'name': name,
            'enabled': True,
            'type': connector_type,
            'config': {}
        }
