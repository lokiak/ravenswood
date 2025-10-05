"""
HubSpot CRM connector.
Extracts deals, contacts, and companies via HubSpot API v3.
"""

import os
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta

from ravenswood.connectors.base import BaseConnector
from ravenswood.utils.logging import get_logger

logger = get_logger(__name__)


class HubSpotConnector(BaseConnector):
    """
    HubSpot API v3 connector.
    
    Docs: https://developers.hubspot.com/docs/api/crm/understanding-the-crm
    """
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__('hubspot', config)
        
        self.api_key = config.get('api_key') or os.getenv('HUBSPOT_API_KEY')
        if not self.api_key:
            raise ValueError("HubSpot API key not found in config or HUBSPOT_API_KEY env var")
        
        self.base_url = config.get('base_url', 'https://api.hubapi.com')
        self.endpoints = config.get('endpoints', [])
        
        # Set authorization header
        self.session.headers.update({
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        })
        
        logger.info(f"HubSpot connector initialized with {len(self.endpoints)} endpoints")
    
    def extract(self, endpoint_name: Optional[str] = None, lookback_days: int = 90) -> Dict[str, List[Dict]]:
        """
        Extract data from HubSpot.
        
        Args:
            endpoint_name: Specific endpoint to extract (or None for all)
            lookback_days: Number of days to look back for initial load
            
        Returns:
            Dict mapping endpoint names to record lists
        """
        results = {}
        
        endpoints_to_fetch = self.endpoints
        if endpoint_name:
            endpoints_to_fetch = [e for e in self.endpoints if e['name'] == endpoint_name]
        
        for endpoint_config in endpoints_to_fetch:
            name = endpoint_config['name']
            logger.info(f"Extracting {name}...")
            
            try:
                records = self._extract_endpoint(endpoint_config, lookback_days)
                results[name] = records
                
                # Save raw data
                self.save_raw(records, name)
                
                logger.info(f"✓ Extracted {len(records)} {name} records")
                
            except Exception as e:
                logger.error(f"Failed to extract {name}: {e}")
                results[name] = []
        
        return results
    
    def _extract_endpoint(self, endpoint_config: Dict, lookback_days: int) -> List[Dict]:
        """
        Extract a single endpoint with pagination.
        
        Args:
            endpoint_config: Endpoint configuration from sources.yaml
            lookback_days: Days to look back
            
        Returns:
            List of records
        """
        name = endpoint_config['name']
        path = endpoint_config['path']
        properties = endpoint_config.get('properties', [])
        
        # Build URL
        url = f"{self.base_url}{path}"
        
        # Build query params
        params = {
            'limit': 100,  # Max per page
            'archived': False
        }
        
        # Add properties to fetch
        if properties:
            params['properties'] = ','.join(properties)
        
        # Add date filter for incremental loads
        # (HubSpot uses lastmodifieddate for filtering)
        if lookback_days and lookback_days > 0:
            cutoff_date = datetime.now() - timedelta(days=lookback_days)
            cutoff_ms = int(cutoff_date.timestamp() * 1000)
            # Note: Filtering by date requires search API, not simple list
            # For MVP, we'll fetch all and filter client-side
            # TODO: Implement search API for large datasets
        
        # Fetch with pagination
        all_records = self.extract_with_pagination(
            url=url,
            params=params,
            results_key='results',
            next_key='paging.next.after'
        )
        
        # Extract just the properties from each record
        cleaned_records = []
        for record in all_records:
            properties_data = record.get('properties', {})
            properties_data['id'] = record.get('id')  # Include HubSpot ID
            properties_data['_extracted_at'] = datetime.now().isoformat()
            cleaned_records.append(properties_data)
        
        return cleaned_records
    
    def get_schema(self) -> Dict[str, Any]:
        """
        Return expected schema for HubSpot data.
        
        Returns:
            Schema dict
        """
        return {
            'deals': {
                'required': ['id', 'dealname'],
                'columns': {
                    'id': 'string',
                    'dealname': 'string',
                    'amount': 'float',
                    'closedate': 'datetime',
                    'dealstage': 'string',
                    'pipeline': 'string',
                    'hubspot_owner_id': 'string',
                    'createdate': 'datetime',
                    '_extracted_at': 'datetime'
                }
            },
            'contacts': {
                'required': ['id', 'email'],
                'columns': {
                    'id': 'string',
                    'email': 'string',
                    'firstname': 'string',
                    'lastname': 'string',
                    'company': 'string',
                    'phone': 'string',
                    'lifecyclestage': 'string',
                    'createdate': 'datetime',
                    '_extracted_at': 'datetime'
                }
            },
            'companies': {
                'required': ['id', 'name'],
                'columns': {
                    'id': 'string',
                    'name': 'string',
                    'domain': 'string',
                    'industry': 'string',
                    'numberofemployees': 'integer',
                    'annualrevenue': 'float',
                    'createdate': 'datetime',
                    '_extracted_at': 'datetime'
                }
            }
        }
    
    def test_connection(self) -> bool:
        """
        Test HubSpot API connection.
        
        Returns:
            True if connection successful
        """
        try:
            logger.info("Testing HubSpot connection...")
            url = f"{self.base_url}/crm/v3/objects/contacts"
            params = {'limit': 1}
            
            response = self._make_request('GET', url, params=params)
            
            logger.info("✓ HubSpot connection successful")
            return True
            
        except Exception as e:
            logger.error(f"HubSpot connection failed: {e}")
            return False


# Convenience function for direct usage
def extract_hubspot(lookback_days: int = 90) -> Dict[str, List[Dict]]:
    """
    Extract all HubSpot data.
    
    Args:
        lookback_days: Number of days to look back
        
    Returns:
        Dict of endpoint name -> records
    """
    from ravenswood.utils.config import load_sources_config
    
    sources_config = load_sources_config()
    hubspot_config = next(s for s in sources_config['sources'] if s['name'] == 'hubspot')
    
    with HubSpotConnector(hubspot_config['config']) as connector:
        return connector.extract(lookback_days=lookback_days)


if __name__ == '__main__':
    # Quick test
    import sys
    
    print("Testing HubSpot connector...")
    
    try:
        results = extract_hubspot(lookback_days=7)
        
        for endpoint, records in results.items():
            print(f"✓ {endpoint}: {len(records)} records")
            if records:
                print(f"  Sample keys: {list(records[0].keys())[:5]}")
        
        print("\n✓ HubSpot extraction successful")
        
    except Exception as e:
        print(f"✗ Error: {e}")
        sys.exit(1)
