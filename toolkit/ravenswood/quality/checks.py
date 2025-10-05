"""
Data quality check implementations.
Supports freshness, completeness, uniqueness, validity, and cross-table checks.
"""

import re
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd

from ravenswood.utils.db import get_db_connection
from ravenswood.utils.logging import get_logger

logger = get_logger(__name__)


class QualityCheck:
    """Base class for all quality checks."""
    
    def __init__(self, check_config: Dict[str, Any]):
        self.config = check_config
        self.name = check_config['name']
        self.check_type = check_config['type']
    
    def run(self, table_name: str) -> Tuple[bool, str, Dict]:
        """
        Run the check.
        
        Returns:
            (passed, message, details)
        """
        raise NotImplementedError


class FreshnessCheck(QualityCheck):
    """Check if data is fresh enough."""
    
    def run(self, table_name: str) -> Tuple[bool, str, Dict]:
        max_age_minutes = self.config.get('max_age_minutes')
        max_age_hours = self.config.get('max_age_hours')
        max_age_days = self.config.get('max_age_days')
        
        # Calculate threshold
        if max_age_minutes:
            threshold = timedelta(minutes=max_age_minutes)
        elif max_age_hours:
            threshold = timedelta(hours=max_age_hours)
        elif max_age_days:
            threshold = timedelta(days=max_age_days)
        else:
            return False, "No freshness threshold configured", {}
        
        # Query for most recent timestamp
        # Assumes table has _extracted_at or updated_at column
        query = f"""
            SELECT 
                MAX(COALESCE(_extracted_at, updated_at, created_at)) as max_timestamp,
                COUNT(*) as row_count
            FROM {table_name}
        """
        
        with get_db_connection() as conn:
            result = pd.read_sql(query, conn)
        
        if result.empty or result['max_timestamp'].iloc[0] is None:
            return False, f"No data found in {table_name}", {}
        
        max_timestamp = pd.to_datetime(result['max_timestamp'].iloc[0])
        now = datetime.now()
        age = now - max_timestamp
        
        passed = age <= threshold
        
        details = {
            'max_timestamp': max_timestamp.isoformat(),
            'age_minutes': int(age.total_seconds() / 60),
            'threshold_minutes': int(threshold.total_seconds() / 60),
            'row_count': int(result['row_count'].iloc[0])
        }
        
        if passed:
            message = f"✓ Data is fresh (age: {age})"
        else:
            message = f"✗ Data is stale (age: {age}, threshold: {threshold})"
        
        return passed, message, details


class CompletenessCheck(QualityCheck):
    """Check if critical columns are sufficiently non-null."""
    
    def run(self, table_name: str) -> Tuple[bool, str, Dict]:
        columns = self.config['columns']
        min_non_null_pct = self.config.get('min_non_null_pct', 95)
        
        # Build query
        column_checks = [
            f"COUNT(*) FILTER (WHERE {col} IS NOT NULL) * 100.0 / COUNT(*) as {col}_pct"
            for col in columns
        ]
        
        query = f"""
            SELECT 
                COUNT(*) as total_rows,
                {', '.join(column_checks)}
            FROM {table_name}
        """
        
        with get_db_connection() as conn:
            result = pd.read_sql(query, conn)
        
        if result.empty:
            return False, f"No data in {table_name}", {}
        
        total_rows = int(result['total_rows'].iloc[0])
        failed_columns = []
        details = {'total_rows': total_rows, 'columns': {}}
        
        for col in columns:
            pct = float(result[f'{col}_pct'].iloc[0])
            details['columns'][col] = {
                'non_null_pct': round(pct, 2),
                'threshold': min_non_null_pct
            }
            
            if pct < min_non_null_pct:
                failed_columns.append(f"{col} ({pct:.1f}%)")
        
        passed = len(failed_columns) == 0
        
        if passed:
            message = f"✓ All {len(columns)} columns meet {min_non_null_pct}% non-null threshold"
        else:
            message = f"✗ Failed columns: {', '.join(failed_columns)}"
        
        return passed, message, details


class UniquenessCheck(QualityCheck):
    """Check if specified columns are unique (typically primary keys)."""
    
    def run(self, table_name: str) -> Tuple[bool, str, Dict]:
        columns = self.config['columns']
        
        # Build column list for GROUP BY
        col_list = ', '.join(columns)
        
        query = f"""
            SELECT 
                COUNT(*) as total_rows,
                COUNT(DISTINCT ({col_list})) as distinct_rows,
                COUNT(*) - COUNT(DISTINCT ({col_list})) as duplicate_count
            FROM {table_name}
        """
        
        with get_db_connection() as conn:
            result = pd.read_sql(query, conn)
        
        total = int(result['total_rows'].iloc[0])
        distinct = int(result['distinct_rows'].iloc[0])
        dupes = int(result['duplicate_count'].iloc[0])
        
        passed = dupes == 0
        
        details = {
            'total_rows': total,
            'distinct_values': distinct,
            'duplicate_count': dupes,
            'duplicate_pct': round(dupes * 100.0 / max(total, 1), 2)
        }
        
        if passed:
            message = f"✓ All {total:,} rows have unique values for [{col_list}]"
        else:
            message = f"✗ Found {dupes:,} duplicate rows ({details['duplicate_pct']}%)"
        
        return passed, message, details


class ValidityCheck(QualityCheck):
    """Check if column values match expected patterns/ranges."""
    
    def run(self, table_name: str) -> Tuple[bool, str, Dict]:
        column = self.config['column']
        rule = self.config['rule']
        
        if rule == 'regex':
            return self._check_regex(table_name, column)
        elif rule == 'range':
            return self._check_range(table_name, column)
        elif rule == 'enum':
            return self._check_enum(table_name, column)
        else:
            return False, f"Unknown validity rule: {rule}", {}
    
    def _check_regex(self, table_name: str, column: str) -> Tuple[bool, str, Dict]:
        pattern = self.config['pattern']
        
        query = f"""
            SELECT 
                COUNT(*) as total_rows,
                COUNT(*) FILTER (WHERE {column} IS NOT NULL) as non_null_rows,
                COUNT(*) FILTER (WHERE {column} ~ %s) as valid_rows
            FROM {table_name}
        """
        
        with get_db_connection() as conn:
            result = pd.read_sql(query, conn, params=(pattern,))
        
        total = int(result['total_rows'].iloc[0])
        non_null = int(result['non_null_rows'].iloc[0])
        valid = int(result['valid_rows'].iloc[0])
        invalid = non_null - valid
        
        passed = invalid == 0
        
        details = {
            'total_rows': total,
            'non_null_rows': non_null,
            'valid_rows': valid,
            'invalid_rows': invalid,
            'pattern': pattern
        }
        
        if passed:
            message = f"✓ All {non_null:,} non-null values match pattern"
        else:
            message = f"✗ {invalid:,} values don't match pattern (e.g., emails)"
        
        return passed, message, details
    
    def _check_range(self, table_name: str, column: str) -> Tuple[bool, str, Dict]:
        min_value = self.config.get('min_value')
        max_value = self.config.get('max_value')
        
        # Handle 'now' keywords
        if max_value and isinstance(max_value, str) and 'now' in max_value:
            # e.g., "now+1day" -> add 1 day to now
            max_value = datetime.now()
            if '+' in str(max_value):
                offset = self.config['max_value'].split('+')[1]
                if 'day' in offset:
                    days = int(offset.replace('day', ''))
                    max_value += timedelta(days=days)
        
        conditions = []
        if min_value is not None:
            conditions.append(f"{column} >= %s")
        if max_value is not None:
            conditions.append(f"{column} <= %s")
        
        where_clause = ' AND '.join(conditions)
        params = [v for v in [min_value, max_value] if v is not None]
        
        query = f"""
            SELECT 
                COUNT(*) as total_rows,
                COUNT(*) FILTER (WHERE {column} IS NOT NULL) as non_null_rows,
                COUNT(*) FILTER (WHERE {where_clause}) as valid_rows,
                MIN({column}) as min_val,
                MAX({column}) as max_val
            FROM {table_name}
        """
        
        with get_db_connection() as conn:
            result = pd.read_sql(query, conn, params=params)
        
        total = int(result['total_rows'].iloc[0])
        non_null = int(result['non_null_rows'].iloc[0])
        valid = int(result['valid_rows'].iloc[0])
        invalid = non_null - valid
        
        passed = invalid == 0
        
        details = {
            'total_rows': total,
            'non_null_rows': non_null,
            'valid_rows': valid,
            'invalid_rows': invalid,
            'min_threshold': str(min_value),
            'max_threshold': str(max_value),
            'actual_min': str(result['min_val'].iloc[0]),
            'actual_max': str(result['max_val'].iloc[0])
        }
        
        if passed:
            message = f"✓ All values within range [{min_value}, {max_value}]"
        else:
            message = f"✗ {invalid:,} values outside range"
        
        return passed, message, details
    
    def _check_enum(self, table_name: str, column: str) -> Tuple[bool, str, Dict]:
        allowed_values = self.config['allowed_values']
        
        # Build IN clause
        placeholders = ', '.join(['%s'] * len(allowed_values))
        
        query = f"""
            SELECT 
                COUNT(*) as total_rows,
                COUNT(*) FILTER (WHERE {column} IS NOT NULL) as non_null_rows,
                COUNT(*) FILTER (WHERE {column} IN ({placeholders})) as valid_rows
            FROM {table_name}
        """
        
        with get_db_connection() as conn:
            result = pd.read_sql(query, conn, params=allowed_values)
        
        total = int(result['total_rows'].iloc[0])
        non_null = int(result['non_null_rows'].iloc[0])
        valid = int(result['valid_rows'].iloc[0])
        invalid = non_null - valid
        
        passed = invalid == 0
        
        details = {
            'total_rows': total,
            'non_null_rows': non_null,
            'valid_rows': valid,
            'invalid_rows': invalid,
            'allowed_values': allowed_values
        }
        
        if passed:
            message = f"✓ All values in allowed list"
        else:
            message = f"✗ {invalid:,} values not in allowed list"
        
        return passed, message, details


class ForeignKeyCheck(QualityCheck):
    """Check referential integrity between tables."""
    
    def run(self, table_name: str) -> Tuple[bool, str, Dict]:
        column = self.config['column']
        ref_table = self.config['references']['table']
        ref_column = self.config['references']['column']
        allow_null = self.config.get('allow_null', True)
        
        null_filter = "" if allow_null else f"AND {column} IS NOT NULL"
        
        query = f"""
            SELECT 
                COUNT(*) as total_rows,
                COUNT(DISTINCT {column}) as distinct_values,
                COUNT(*) FILTER (WHERE {column} IS NULL) as null_count,
                COUNT(*) FILTER (
                    WHERE {column} IS NOT NULL 
                    AND {column} NOT IN (SELECT {ref_column} FROM {ref_table})
                ) as orphan_count
            FROM {table_name}
        """
        
        with get_db_connection() as conn:
            result = pd.read_sql(query, conn)
        
        total = int(result['total_rows'].iloc[0])
        orphans = int(result['orphan_count'].iloc[0])
        null_count = int(result['null_count'].iloc[0])
        
        passed = orphans == 0
        if not allow_null and null_count > 0:
            passed = False
        
        details = {
            'total_rows': total,
            'orphan_count': orphans,
            'null_count': null_count,
            'reference': f"{ref_table}.{ref_column}"
        }
        
        if passed:
            message = f"✓ All foreign keys valid ({ref_table}.{ref_column})"
        else:
            message = f"✗ {orphans:,} orphan records"
            if not allow_null and null_count > 0:
                message += f", {null_count:,} nulls (not allowed)"
        
        return passed, message, details


def run_check(table_name: str, check_config: Dict) -> Dict[str, Any]:
    """
    Run a single quality check.
    
    Returns:
        Result dict with passed, message, details
    """
    check_type = check_config['type']
    
    # Map check types to classes
    check_classes = {
        'freshness': FreshnessCheck,
        'completeness': CompletenessCheck,
        'uniqueness': UniquenessCheck,
        'validity': ValidityCheck,
        'foreign_key': ForeignKeyCheck
    }
    
    if check_type not in check_classes:
        return {
            'passed': False,
            'message': f"Unknown check type: {check_type}",
            'details': {}
        }
    
    try:
        check = check_classes[check_type](check_config)
        passed, message, details = check.run(table_name)
        
        return {
            'check_name': check_config['name'],
            'check_type': check_type,
            'table': table_name,
            'passed': passed,
            'message': message,
            'details': details,
            'timestamp': datetime.now().isoformat()
        }
    
    except Exception as e:
        logger.error(f"Check failed with exception: {e}")
        return {
            'check_name': check_config['name'],
            'check_type': check_type,
            'table': table_name,
            'passed': False,
            'message': f"Check error: {str(e)}",
            'details': {},
            'timestamp': datetime.now().isoformat()
        }


def run_all_checks(quality_config: Dict) -> List[Dict]:
    """
    Run all quality checks defined in config.
    
    Returns:
        List of check results
    """
    results = []
    
    # Run Tier-0 checks
    for table_config in quality_config.get('tier_0_tables', []):
        table_name = table_config['table']
        logger.info(f"Running Tier-0 checks for {table_name}...")
        
        for check_config in table_config.get('checks', []):
            result = run_check(table_name, check_config)
            result['tier'] = 0
            results.append(result)
    
    # Run Tier-1 checks
    for table_config in quality_config.get('tier_1_tables', []):
        table_name = table_config['table']
        logger.info(f"Running Tier-1 checks for {table_name}...")
        
        for check_config in table_config.get('checks', []):
            result = run_check(table_name, check_config)
            result['tier'] = 1
            results.append(result)
    
    return results
