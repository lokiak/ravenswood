"""
Base connector class for all data sources.
Provides common functionality: retry logic, rate limiting, error handling.
"""

import time
import json
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from datetime import datetime
import requests
from pathlib import Path

from ravenswood.utils.logging import get_logger

logger = get_logger(__name__)


class BaseConnector(ABC):
    """
    Abstract base class for all data source connectors.
    
    Subclasses must implement:
    - extract(): fetch data from source
    - get_schema(): return expected schema
    """
    
    def __init__(self, name: str, config: Dict[str, Any]):
        """
        Initialize connector.
        
        Args:
            name: Connector name (e.g., 'hubspot', 'stripe')
            config: Configuration dict from sources.yaml
        """
        self.name = name
        self.config = config
        self.session = requests.Session()
        
        # Retry configuration
        self.max_retries = config.get('max_retries', 3)
        self.retry_backoff = config.get('retry_backoff', 5)
        
        # Rate limiting
        self.rate_limit_per_second = config.get('rate_limit_per_second', 10)
        self.last_request_time = 0
        
        logger.info(f"Initialized {self.name} connector")
    
    @abstractmethod
    def extract(self, **kwargs) -> List[Dict[str, Any]]:
        """
        Extract data from the source.
        
        Returns:
            List of records as dictionaries
        """
        pass
    
    @abstractmethod
    def get_schema(self) -> Dict[str, Any]:
        """
        Return expected schema for this connector.
        
        Returns:
            Schema dict with column names and types
        """
        pass
    
    def _rate_limit(self):
        """Enforce rate limiting between requests."""
        if self.rate_limit_per_second:
            min_interval = 1.0 / self.rate_limit_per_second
            elapsed = time.time() - self.last_request_time
            if elapsed < min_interval:
                sleep_time = min_interval - elapsed
                logger.debug(f"Rate limiting: sleeping {sleep_time:.2f}s")
                time.sleep(sleep_time)
        
        self.last_request_time = time.time()
    
    def _make_request(
        self,
        method: str,
        url: str,
        headers: Optional[Dict] = None,
        params: Optional[Dict] = None,
        json_data: Optional[Dict] = None,
        timeout: int = 30
    ) -> requests.Response:
        """
        Make HTTP request with retry logic and rate limiting.
        
        Args:
            method: HTTP method (GET, POST, etc.)
            url: Full URL
            headers: Request headers
            params: Query parameters
            json_data: JSON body
            timeout: Request timeout in seconds
            
        Returns:
            Response object
            
        Raises:
            requests.RequestException: If all retries fail
        """
        self._rate_limit()
        
        for attempt in range(self.max_retries):
            try:
                logger.debug(f"Request: {method} {url} (attempt {attempt + 1}/{self.max_retries})")
                
                response = self.session.request(
                    method=method,
                    url=url,
                    headers=headers,
                    params=params,
                    json=json_data,
                    timeout=timeout
                )
                
                # Raise for 4xx/5xx status codes
                response.raise_for_status()
                
                return response
                
            except requests.exceptions.RequestException as e:
                logger.warning(f"Request failed (attempt {attempt + 1}): {e}")
                
                # Don't retry on client errors (4xx)
                if hasattr(e, 'response') and e.response is not None:
                    if 400 <= e.response.status_code < 500:
                        logger.error(f"Client error {e.response.status_code}, not retrying")
                        raise
                
                # Retry on server errors (5xx) and network issues
                if attempt < self.max_retries - 1:
                    backoff = self.retry_backoff * (2 ** attempt)  # Exponential backoff
                    logger.info(f"Retrying in {backoff}s...")
                    time.sleep(backoff)
                else:
                    logger.error(f"All retries exhausted for {url}")
                    raise
    
    def save_raw(self, data: List[Dict], endpoint: str) -> Path:
        """
        Save raw extracted data to JSON file.
        
        Args:
            data: List of records
            endpoint: Endpoint name (for filename)
            
        Returns:
            Path to saved file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self.name}_{endpoint}_{timestamp}.json"
        filepath = Path("data/raw") / filename
        
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2, default=str)
        
        logger.info(f"Saved {len(data)} records to {filepath}")
        return filepath
    
    def validate_record(self, record: Dict, schema: Dict) -> bool:
        """
        Validate a single record against expected schema.
        
        Args:
            record: Data record
            schema: Expected schema
            
        Returns:
            True if valid, False otherwise
        """
        # Basic validation: check required fields exist
        required_fields = schema.get('required', [])
        for field in required_fields:
            if field not in record:
                logger.warning(f"Missing required field: {field}")
                return False
        
        return True
    
    def extract_with_pagination(
        self,
        url: str,
        params: Dict,
        results_key: str = 'results',
        next_key: str = 'paging.next.after'
    ) -> List[Dict]:
        """
        Extract data with automatic pagination handling.
        
        Args:
            url: Base URL
            params: Initial query parameters
            results_key: JSON key for results array
            next_key: JSON key for next page token (dot notation)
            
        Returns:
            All records across all pages
        """
        all_records = []
        page = 1
        
        while True:
            logger.info(f"Fetching page {page}...")
            
            response = self._make_request('GET', url, params=params)
            data = response.json()
            
            # Extract records using results_key
            records = data
            for key in results_key.split('.'):
                records = records.get(key, [])
            
            if not isinstance(records, list):
                logger.warning(f"Expected list at '{results_key}', got {type(records)}")
                break
            
            all_records.extend(records)
            logger.info(f"Page {page}: {len(records)} records (total: {len(all_records)})")
            
            # Check for next page
            next_token = data
            for key in next_key.split('.'):
                next_token = next_token.get(key)
                if next_token is None:
                    break
            
            if not next_token:
                logger.info("No more pages")
                break
            
            # Update params for next page
            params['after'] = next_token
            page += 1
        
        return all_records
    
    def close(self):
        """Close connector and clean up resources."""
        self.session.close()
        logger.info(f"Closed {self.name} connector")
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
