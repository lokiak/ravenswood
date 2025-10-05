#!/usr/bin/env python3
"""
Initialize database schema.
Creates schemas, tables, and initial configuration.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils.db import (
    create_schema,
    execute_sql,
    test_connection,
    get_database_size
)
from src.utils.logging import get_logger, setup_logging

# Setup logging
setup_logging()
logger = get_logger(__name__)


def init_schemas():
    """Create database schemas."""
    logger.info("Creating schemas...")
    
    schemas = ['staging', 'core', 'marts', 'quarantine']
    
    for schema in schemas:
        create_schema(schema)
    
    logger.info(f"✓ Created {len(schemas)} schemas")


def init_kpi_dictionary():
    """Initialize KPI dictionary table."""
    logger.info("Creating KPI dictionary...")
    
    sql = """
        CREATE TABLE IF NOT EXISTS marts.kpi_dictionary (
            kpi_name VARCHAR(255) PRIMARY KEY,
            description TEXT,
            sql_template TEXT,
            owner_email VARCHAR(255),
            refresh_cadence VARCHAR(50),
            data_sources TEXT[],
            created_at TIMESTAMPTZ DEFAULT NOW(),
            updated_at TIMESTAMPTZ DEFAULT NOW()
        );
        
        -- Insert example KPIs
        INSERT INTO marts.kpi_dictionary (kpi_name, description, sql_template, owner_email, refresh_cadence, data_sources)
        VALUES 
            ('monthly_revenue', 'Total revenue per month', 'SELECT DATE_TRUNC(''month'', transaction_date) as month, SUM(amount) as revenue FROM core.transactions WHERE status = ''succeeded'' GROUP BY 1', 'finance@example.com', 'daily', ARRAY['stripe']),
            ('customer_count', 'Total number of customers', 'SELECT COUNT(DISTINCT customer_id) FROM core.customers', 'ops@example.com', 'daily', ARRAY['hubspot', 'stripe']),
            ('avg_deal_size', 'Average deal amount', 'SELECT AVG(amount) FROM core.deals WHERE status = ''closed_won''', 'sales@example.com', 'daily', ARRAY['hubspot'])
        ON CONFLICT (kpi_name) DO NOTHING;
    """
    
    execute_sql(sql)
    logger.info("✓ KPI dictionary initialized")


def init_quality_log():
    """Initialize quality check log table."""
    logger.info("Creating quality log...")
    
    sql = """
        CREATE TABLE IF NOT EXISTS marts.quality_check_log (
            id SERIAL PRIMARY KEY,
            run_id VARCHAR(50),
            check_name VARCHAR(255),
            check_type VARCHAR(50),
            table_name VARCHAR(255),
            tier INTEGER,
            passed BOOLEAN,
            message TEXT,
            details JSONB,
            timestamp TIMESTAMPTZ DEFAULT NOW()
        );
        
        CREATE INDEX IF NOT EXISTS idx_quality_log_timestamp ON marts.quality_check_log(timestamp);
        CREATE INDEX IF NOT EXISTS idx_quality_log_table ON marts.quality_check_log(table_name);
    """
    
    execute_sql(sql)
    logger.info("✓ Quality log initialized")


def init_pipeline_runs():
    """Initialize pipeline runs tracking table."""
    logger.info("Creating pipeline runs table...")
    
    sql = """
        CREATE TABLE IF NOT EXISTS marts.pipeline_runs (
            run_id VARCHAR(50) PRIMARY KEY,
            status VARCHAR(20),
            start_time TIMESTAMPTZ,
            end_time TIMESTAMPTZ,
            duration_seconds NUMERIC,
            records_extracted INTEGER,
            records_staged INTEGER,
            models_run INTEGER,
            checks_passed INTEGER,
            checks_failed INTEGER,
            summary JSONB,
            created_at TIMESTAMPTZ DEFAULT NOW()
        );
        
        CREATE INDEX IF NOT EXISTS idx_pipeline_runs_start ON marts.pipeline_runs(start_time);
    """
    
    execute_sql(sql)
    logger.info("✓ Pipeline runs table initialized")


def main():
    """Initialize database."""
    logger.info("=" * 60)
    logger.info("RAVENSWOOD DATABASE INITIALIZATION")
    logger.info("=" * 60)
    
    # Test connection
    if not test_connection():
        logger.error("✗ Cannot connect to database")
        return 1
    
    try:
        # Create schemas
        init_schemas()
        
        # Create system tables
        init_kpi_dictionary()
        init_quality_log()
        init_pipeline_runs()
        
        # Show database size
        db_size = get_database_size()
        logger.info(f"\nDatabase size: {db_size}")
        
        logger.info("\n" + "=" * 60)
        logger.info("✓ DATABASE INITIALIZATION COMPLETE")
        logger.info("=" * 60)
        
        return 0
    
    except Exception as e:
        logger.error(f"✗ Initialization failed: {e}", exc_info=True)
        return 1


if __name__ == '__main__':
    sys.exit(main())
