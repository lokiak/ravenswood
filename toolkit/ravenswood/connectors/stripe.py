"""
Stripe payments connector.
Extracts charges, customers, and subscriptions via Stripe API.
"""

import os
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta

from ravenswood.connectors.base import BaseConnector
from ravenswood.utils.logging import get_logger

logger = get_logger(__name__)


class StripeConnector(BaseConnector):
    """
    Stripe API connector.
    
    Docs: https://stripe.com/docs/api
    """
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__('stripe', config)
        
        self.api_key = config.get('api_key') or os.getenv('STRIPE_API_KEY')
        if not self.api_key:
            raise ValueError("Stripe API key not found in config or STRIPE_API_KEY env var")
        
        self.base_url = config.get('base_url', 'https://api.stripe.com/v1')
        self.endpoints = config.get('endpoints', [])
        
        # Set authorization header
        self.session.headers.update({
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/x-www-form-urlencoded'
        })
        
        logger.info(f"Stripe connector initialized with {len(self.endpoints)} endpoints")
    
    def extract(self, endpoint_name: Optional[str] = None, lookback_days: int = 90) -> Dict[str, List[Dict]]:
        """
        Extract data from Stripe.
        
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
        
        # Calculate timestamp for lookback
        cutoff_timestamp = None
        if lookback_days and lookback_days > 0:
            cutoff_date = datetime.now() - timedelta(days=lookback_days)
            cutoff_timestamp = int(cutoff_date.timestamp())
        
        for endpoint_config in endpoints_to_fetch:
            name = endpoint_config['name']
            logger.info(f"Extracting {name}...")
            
            try:
                records = self._extract_endpoint(endpoint_config, cutoff_timestamp)
                results[name] = records
                
                # Save raw data
                self.save_raw(records, name)
                
                logger.info(f"✓ Extracted {len(records)} {name} records")
                
            except Exception as e:
                logger.error(f"Failed to extract {name}: {e}")
                results[name] = []
        
        return results
    
    def _extract_endpoint(self, endpoint_config: Dict, cutoff_timestamp: Optional[int]) -> List[Dict]:
        """
        Extract a single endpoint with pagination.
        
        Args:
            endpoint_config: Endpoint configuration from sources.yaml
            cutoff_timestamp: Unix timestamp for filtering (or None)
            
        Returns:
            List of records
        """
        name = endpoint_config['name']
        path = endpoint_config['path']
        params = endpoint_config.get('params', {}).copy()
        
        # Build URL
        url = f"{self.base_url}{path}"
        
        # Add created timestamp filter
        if cutoff_timestamp:
            params['created[gte]'] = cutoff_timestamp
        
        # Stripe uses different pagination
        all_records = self._extract_stripe_pagination(url, params)
        
        # Add metadata
        for record in all_records:
            record['_extracted_at'] = datetime.now().isoformat()
        
        return all_records
    
    def _extract_stripe_pagination(self, url: str, params: Dict) -> List[Dict]:
        """
        Extract data with Stripe-specific pagination.
        
        Stripe uses cursor-based pagination with 'starting_after' parameter.
        
        Args:
            url: API endpoint URL
            params: Query parameters
            
        Returns:
            All records across all pages
        """
        all_records = []
        page = 1
        
        while True:
            logger.info(f"Fetching page {page}...")
            
            response = self._make_request('GET', url, params=params)
            data = response.json()
            
            # Stripe wraps results in 'data' array
            records = data.get('data', [])
            
            if not records:
                logger.info("No more records")
                break
            
            all_records.extend(records)
            logger.info(f"Page {page}: {len(records)} records (total: {len(all_records)})")
            
            # Check if there are more pages
            has_more = data.get('has_more', False)
            
            if not has_more:
                logger.info("No more pages")
                break
            
            # Update params for next page
            # Use last record's ID as cursor
            last_id = records[-1].get('id')
            if last_id:
                params['starting_after'] = last_id
            else:
                logger.warning("No ID found in last record, stopping pagination")
                break
            
            page += 1
        
        return all_records
    
    def get_schema(self) -> Dict[str, Any]:
        """
        Return expected schema for Stripe data.
        
        Returns:
            Schema dict
        """
        return {
            'charges': {
                'required': ['id', 'amount', 'currency', 'status'],
                'columns': {
                    'id': 'string',
                    'amount': 'integer',  # Amount in cents
                    'amount_captured': 'integer',
                    'amount_refunded': 'integer',
                    'currency': 'string',
                    'status': 'string',
                    'customer': 'string',
                    'description': 'string',
                    'created': 'timestamp',
                    'paid': 'boolean',
                    'refunded': 'boolean',
                    '_extracted_at': 'datetime'
                }
            },
            'customers': {
                'required': ['id', 'email'],
                'columns': {
                    'id': 'string',
                    'email': 'string',
                    'name': 'string',
                    'phone': 'string',
                    'description': 'string',
                    'created': 'timestamp',
                    'balance': 'integer',
                    'delinquent': 'boolean',
                    '_extracted_at': 'datetime'
                }
            },
            'subscriptions': {
                'required': ['id', 'customer', 'status'],
                'columns': {
                    'id': 'string',
                    'customer': 'string',
                    'status': 'string',
                    'current_period_start': 'timestamp',
                    'current_period_end': 'timestamp',
                    'created': 'timestamp',
                    'cancel_at_period_end': 'boolean',
                    'canceled_at': 'timestamp',
                    '_extracted_at': 'datetime'
                }
            }
        }
    
    def test_connection(self) -> bool:
        """
        Test Stripe API connection.
        
        Returns:
            True if connection successful
        """
        try:
            logger.info("Testing Stripe connection...")
            url = f"{self.base_url}/customers"
            params = {'limit': 1}
            
            response = self._make_request('GET', url, params=params)
            
            logger.info("✓ Stripe connection successful")
            return True
            
        except Exception as e:
            logger.error(f"Stripe connection failed: {e}")
            return False


# Convenience function for direct usage
def extract_stripe(lookback_days: int = 90) -> Dict[str, List[Dict]]:
    """
    Extract all Stripe data.
    
    Args:
        lookback_days: Number of days to look back
        
    Returns:
        Dict of endpoint name -> records
    """
    from ravenswood.utils.config import load_sources_config
    
    sources_config = load_sources_config()
    stripe_config = next(s for s in sources_config['sources'] if s['name'] == 'stripe')
    
    with StripeConnector(stripe_config['config']) as connector:
        return connector.extract(lookback_days=lookback_days)


if __name__ == '__main__':
    # Quick test
    import sys
    
    print("Testing Stripe connector...")
    
    try:
        results = extract_stripe(lookback_days=7)
        
        for endpoint, records in results.items():
            print(f"✓ {endpoint}: {len(records)} records")
            if records:
                print(f"  Sample keys: {list(records[0].keys())[:5]}")
        
        print("\n✓ Stripe extraction successful")
        
    except Exception as e:
        print(f"✗ Error: {e}")
        sys.exit(1)
