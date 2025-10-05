"""
Database utilities for PostgreSQL connections and operations.
"""

import os
from contextlib import contextmanager
from typing import Any, Dict, List, Optional
import psycopg2
from psycopg2.extras import RealDictCursor
import pandas as pd
from sqlalchemy import create_engine

from ravenswood.utils.logging import get_logger

logger = get_logger(__name__)


def get_connection_string() -> str:
    """
    Get PostgreSQL connection string from environment.
    
    Returns:
        Connection string (postgresql://user:pass@host:port/db)
    """
    host = os.getenv('POSTGRES_HOST', 'localhost')
    port = os.getenv('POSTGRES_PORT', '5432')
    db = os.getenv('POSTGRES_DB', 'ravenswood')
    user = os.getenv('POSTGRES_USER', 'ravenswood')
    password = os.getenv('POSTGRES_PASSWORD', 'changeme')
    
    return f"postgresql://{user}:{password}@{host}:{port}/{db}"


@contextmanager
def get_db_connection():
    """
    Context manager for database connections.
    
    Usage:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM table")
    """
    conn = None
    try:
        conn_string = get_connection_string()
        conn = psycopg2.connect(conn_string)
        yield conn
        conn.commit()
    except Exception as e:
        if conn:
            conn.rollback()
        logger.error(f"Database error: {e}")
        raise
    finally:
        if conn:
            conn.close()


def get_sqlalchemy_engine():
    """
    Get SQLAlchemy engine for pandas operations.
    
    Returns:
        SQLAlchemy engine
    """
    conn_string = get_connection_string()
    return create_engine(conn_string)


def execute_sql(sql: str, params: Optional[tuple] = None) -> None:
    """
    Execute a SQL statement.
    
    Args:
        sql: SQL statement
        params: Query parameters (for parameterized queries)
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(sql, params)
        logger.debug(f"Executed: {sql[:100]}...")


def execute_sql_file(filepath: str) -> None:
    """
    Execute SQL from a file.
    
    Args:
        filepath: Path to SQL file
    """
    with open(filepath, 'r') as f:
        sql = f.read()
    
    logger.info(f"Executing SQL file: {filepath}")
    execute_sql(sql)


def query_to_df(sql: str, params: Optional[tuple] = None) -> pd.DataFrame:
    """
    Execute query and return results as DataFrame.
    
    Args:
        sql: SQL query
        params: Query parameters
        
    Returns:
        DataFrame with results
    """
    with get_db_connection() as conn:
        return pd.read_sql(sql, conn, params=params)


def df_to_table(
    df: pd.DataFrame,
    table_name: str,
    schema: str = 'public',
    if_exists: str = 'append',
    index: bool = False
) -> None:
    """
    Write DataFrame to database table.
    
    Args:
        df: DataFrame to write
        table_name: Target table name
        schema: Database schema
        if_exists: 'fail', 'replace', or 'append'
        index: Whether to write DataFrame index
    """
    engine = get_sqlalchemy_engine()
    
    logger.info(f"Writing {len(df)} rows to {schema}.{table_name} (mode: {if_exists})")
    
    df.to_sql(
        name=table_name,
        con=engine,
        schema=schema,
        if_exists=if_exists,
        index=index,
        method='multi',
        chunksize=1000
    )
    
    logger.info(f"✓ Written to {schema}.{table_name}")


def table_exists(table_name: str, schema: str = 'public') -> bool:
    """
    Check if table exists.
    
    Args:
        table_name: Table name
        schema: Schema name
        
    Returns:
        True if table exists
    """
    sql = """
        SELECT EXISTS (
            SELECT FROM information_schema.tables 
            WHERE table_schema = %s 
            AND table_name = %s
        )
    """
    
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(sql, (schema, table_name))
        return cursor.fetchone()[0]


def get_table_row_count(table_name: str, schema: str = 'public') -> int:
    """
    Get row count for a table.
    
    Args:
        table_name: Table name
        schema: Schema name
        
    Returns:
        Row count
    """
    sql = f"SELECT COUNT(*) FROM {schema}.{table_name}"
    
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(sql)
        return cursor.fetchone()[0]


def create_schema(schema_name: str) -> None:
    """
    Create database schema if it doesn't exist.
    
    Args:
        schema_name: Schema name
    """
    sql = f"CREATE SCHEMA IF NOT EXISTS {schema_name}"
    execute_sql(sql)
    logger.info(f"✓ Schema '{schema_name}' ready")


def truncate_table(table_name: str, schema: str = 'public') -> None:
    """
    Truncate a table.
    
    Args:
        table_name: Table name
        schema: Schema name
    """
    sql = f"TRUNCATE TABLE {schema}.{table_name} CASCADE"
    execute_sql(sql)
    logger.info(f"✓ Truncated {schema}.{table_name}")


def drop_table(table_name: str, schema: str = 'public') -> None:
    """
    Drop a table if it exists.
    
    Args:
        table_name: Table name
        schema: Schema name
    """
    sql = f"DROP TABLE IF EXISTS {schema}.{table_name} CASCADE"
    execute_sql(sql)
    logger.info(f"✓ Dropped {schema}.{table_name}")


def get_table_columns(table_name: str, schema: str = 'public') -> List[Dict[str, Any]]:
    """
    Get column information for a table.
    
    Args:
        table_name: Table name
        schema: Schema name
        
    Returns:
        List of column dicts with name, type, nullable
    """
    sql = """
        SELECT 
            column_name,
            data_type,
            is_nullable,
            column_default
        FROM information_schema.columns
        WHERE table_schema = %s
        AND table_name = %s
        ORDER BY ordinal_position
    """
    
    df = query_to_df(sql, (schema, table_name))
    return df.to_dict('records')


def vacuum_analyze(table_name: Optional[str] = None) -> None:
    """
    Run VACUUM ANALYZE to update statistics.
    
    Args:
        table_name: Specific table (or None for all tables)
    """
    if table_name:
        sql = f"VACUUM ANALYZE {table_name}"
    else:
        sql = "VACUUM ANALYZE"
    
    # VACUUM can't run in a transaction
    conn_string = get_connection_string()
    conn = psycopg2.connect(conn_string)
    conn.set_isolation_level(psycopg2.extensions.ISOLATION_LEVEL_AUTOCOMMIT)
    
    try:
        cursor = conn.cursor()
        cursor.execute(sql)
        logger.info(f"✓ VACUUM ANALYZE complete")
    finally:
        conn.close()


def get_database_size() -> str:
    """
    Get current database size.
    
    Returns:
        Human-readable size string (e.g., "42 MB")
    """
    db_name = os.getenv('POSTGRES_DB', 'ravenswood')
    sql = f"SELECT pg_size_pretty(pg_database_size('{db_name}'))"
    
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(sql)
        return cursor.fetchone()[0]


def test_connection() -> bool:
    """
    Test database connection.
    
    Returns:
        True if connection successful
    """
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            
            if result[0] == 1:
                logger.info("✓ Database connection successful")
                return True
            else:
                logger.error("Database connection test failed")
                return False
    
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        return False


if __name__ == '__main__':
    # Quick test
    print("Testing database connection...")
    
    if test_connection():
        print("✓ Connection successful")
        print(f"Database size: {get_database_size()}")
    else:
        print("✗ Connection failed")
