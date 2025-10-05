"""
Main pipeline orchestrator.
Coordinates extraction, transformation, quality checks, and loading.
"""

from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any
import pandas as pd

from ravenswood.utils.config import (
    load_sources_config,
    get_enabled_sources,
    get_initial_lookback_days,
    is_demo_mode
)
from ravenswood.utils.db import (
    df_to_table,
    execute_sql_file,
    create_schema,
    get_table_row_count,
    vacuum_analyze
)
from ravenswood.utils.logging import get_logger

logger = get_logger(__name__)


class Pipeline:
    """
    Main data pipeline orchestrator.
    
    Phases:
    1. Extract: Pull data from sources
    2. Stage: Load raw data to staging tables
    3. Transform: Run SQL transformations (stg -> core -> marts)
    4. Quality: Run data quality checks
    5. Report: Generate status report
    """
    
    def __init__(self, lookback_days: int = None):
        """
        Initialize pipeline.
        
        Args:
            lookback_days: Days to look back (None = use config default)
        """
        self.lookback_days = lookback_days or get_initial_lookback_days()
        self.demo_mode = is_demo_mode()
        self.run_id = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        logger.info(f"Pipeline initialized (run_id: {self.run_id})")
        logger.info(f"  Lookback days: {self.lookback_days}")
        logger.info(f"  Demo mode: {self.demo_mode}")
    
    def run(self) -> Dict[str, Any]:
        """
        Run full pipeline.
        
        Returns:
            Pipeline run summary
        """
        start_time = datetime.now()
        summary = {
            'run_id': self.run_id,
            'start_time': start_time.isoformat(),
            'phases': {}
        }
        
        logger.info("=" * 60)
        logger.info(f"STARTING PIPELINE RUN: {self.run_id}")
        logger.info("=" * 60)
        
        try:
            # Phase 1: Extract
            logger.info("\n[PHASE 1/5] EXTRACT")
            extract_result = self.extract()
            summary['phases']['extract'] = extract_result
            
            # Phase 2: Stage
            logger.info("\n[PHASE 2/5] STAGE")
            stage_result = self.stage(extract_result)
            summary['phases']['stage'] = stage_result
            
            # Phase 3: Transform
            logger.info("\n[PHASE 3/5] TRANSFORM")
            transform_result = self.transform()
            summary['phases']['transform'] = transform_result
            
            # Phase 4: Quality
            logger.info("\n[PHASE 4/5] QUALITY CHECKS")
            quality_result = self.quality_checks()
            summary['phases']['quality'] = quality_result
            
            # Phase 5: Finalize
            logger.info("\n[PHASE 5/5] FINALIZE")
            finalize_result = self.finalize()
            summary['phases']['finalize'] = finalize_result
            
            # Success
            summary['status'] = 'success'
            summary['end_time'] = datetime.now().isoformat()
            summary['duration_seconds'] = (datetime.now() - start_time).total_seconds()
            
            logger.info("\n" + "=" * 60)
            logger.info(f"✓ PIPELINE COMPLETED SUCCESSFULLY")
            logger.info(f"  Duration: {summary['duration_seconds']:.1f}s")
            logger.info("=" * 60)
            
        except Exception as e:
            summary['status'] = 'failed'
            summary['error'] = str(e)
            summary['end_time'] = datetime.now().isoformat()
            
            logger.error("\n" + "=" * 60)
            logger.error(f"✗ PIPELINE FAILED: {e}")
            logger.error("=" * 60)
            raise
        
        return summary
    
    def extract(self) -> Dict[str, Any]:
        """
        Phase 1: Extract data from all enabled sources.
        
        Returns:
            Extraction summary
        """
        sources_config = load_sources_config()
        enabled_sources = get_enabled_sources(sources_config)
        
        results = {
            'sources_attempted': len(enabled_sources),
            'sources_succeeded': 0,
            'sources_failed': 0,
            'total_records': 0,
            'source_details': []
        }
        
        if self.demo_mode:
            logger.warning("Demo mode: Using sample data instead of real sources")
            return self._extract_demo_data(results)
        
        # Import connectors dynamically
        from ravenswood.connectors.hubspot import HubSpotConnector
        from ravenswood.connectors.stripe import StripeConnector
        
        connector_map = {
            'hubspot': HubSpotConnector,
            'stripe': StripeConnector
        }
        
        for source_config in enabled_sources:
            source_name = source_config['name']
            source_type = source_config['type']
            
            logger.info(f"\nExtracting from {source_name}...")
            
            try:
                # Get appropriate connector
                if source_name in connector_map:
                    connector_class = connector_map[source_name]
                    
                    with connector_class(source_config['config']) as connector:
                        data = connector.extract(lookback_days=self.lookback_days)
                        
                        record_count = sum(len(records) for records in data.values())
                        
                        results['sources_succeeded'] += 1
                        results['total_records'] += record_count
                        results['source_details'].append({
                            'source': source_name,
                            'status': 'success',
                            'records': record_count,
                            'endpoints': list(data.keys())
                        })
                        
                        logger.info(f"✓ {source_name}: {record_count} records")
                else:
                    logger.warning(f"No connector for {source_name} (type: {source_type})")
                    results['sources_failed'] += 1
                    results['source_details'].append({
                        'source': source_name,
                        'status': 'skipped',
                        'reason': 'No connector implemented'
                    })
            
            except Exception as e:
                logger.error(f"✗ {source_name} failed: {e}")
                results['sources_failed'] += 1
                results['source_details'].append({
                    'source': source_name,
                    'status': 'failed',
                    'error': str(e)
                })
        
        logger.info(f"\n✓ Extracted {results['total_records']:,} total records from {results['sources_succeeded']} sources")
        return results
    
    def _extract_demo_data(self, results: Dict) -> Dict:
        """Generate sample demo data."""
        logger.info("Generating demo data...")
        
        # Create sample data
        demo_data = {
            'deals': pd.DataFrame({
                'id': ['DEMO1', 'DEMO2', 'DEMO3'],
                'dealname': ['Demo Deal 1', 'Demo Deal 2', 'Demo Deal 3'],
                'amount': [10000, 25000, 50000],
                'dealstage': ['qualified', 'proposal', 'closed_won'],
                'createdate': pd.to_datetime(['2024-01-01', '2024-01-15', '2024-02-01'])
            }),
            'customers': pd.DataFrame({
                'id': ['CUST1', 'CUST2', 'CUST3'],
                'email': ['demo1@example.com', 'demo2@example.com', 'demo3@example.com'],
                'name': ['Demo Customer 1', 'Demo Customer 2', 'Demo Customer 3'],
                'created_at': pd.to_datetime(['2024-01-01', '2024-01-10', '2024-01-20'])
            })
        }
        
        # Save demo data
        for endpoint, df in demo_data.items():
            filepath = Path(f"data/raw/demo_{endpoint}_{self.run_id}.json")
            df.to_json(filepath, orient='records', indent=2)
        
        results['sources_succeeded'] = 1
        results['total_records'] = sum(len(df) for df in demo_data.values())
        results['source_details'] = [{
            'source': 'demo',
            'status': 'success',
            'records': results['total_records']
        }]
        
        logger.info(f"✓ Generated {results['total_records']} demo records")
        return results
    
    def stage(self, extract_result: Dict) -> Dict[str, Any]:
        """
        Phase 2: Load extracted data to staging tables.
        
        Args:
            extract_result: Results from extract phase
            
        Returns:
            Staging summary
        """
        # Ensure staging schema exists
        create_schema('staging')
        
        results = {
            'tables_loaded': 0,
            'total_rows': 0,
            'table_details': []
        }
        
        # Load JSON files from data/raw
        raw_dir = Path('data/raw')
        json_files = list(raw_dir.glob(f'*_{self.run_id}.json'))
        
        logger.info(f"Found {len(json_files)} files to stage")
        
        for json_file in json_files:
            try:
                # Parse filename to get source and endpoint
                # Format: {source}_{endpoint}_{timestamp}.json
                parts = json_file.stem.split('_')
                source = parts[0]
                endpoint = parts[1] if len(parts) > 1 else 'data'
                
                table_name = f"stg_{source}_{endpoint}"
                
                logger.info(f"Loading {json_file.name} -> staging.{table_name}")
                
                # Load JSON to DataFrame
                df = pd.read_json(json_file)
                
                # Add metadata columns
                df['_extracted_at'] = datetime.now()
                df['_run_id'] = self.run_id
                
                # Write to staging table
                df_to_table(df, table_name, schema='staging', if_exists='replace')
                
                results['tables_loaded'] += 1
                results['total_rows'] += len(df)
                results['table_details'].append({
                    'table': table_name,
                    'rows': len(df),
                    'columns': list(df.columns)
                })
                
                logger.info(f"✓ Loaded {len(df)} rows to staging.{table_name}")
            
            except Exception as e:
                logger.error(f"✗ Failed to stage {json_file.name}: {e}")
        
        logger.info(f"\n✓ Staged {results['total_rows']:,} rows across {results['tables_loaded']} tables")
        return results
    
    def transform(self) -> Dict[str, Any]:
        """
        Phase 3: Run SQL transformations (stg -> core -> marts).
        
        Returns:
            Transform summary
        """
        results = {
            'models_run': 0,
            'models_failed': 0,
            'model_details': []
        }
        
        # Ensure schemas exist
        create_schema('core')
        create_schema('marts')
        
        # Run SQL models in order: staging -> core -> marts
        sql_dirs = [
            ('staging', Path('sql/staging')),
            ('core', Path('sql/core')),
            ('marts', Path('sql/marts'))
        ]
        
        for layer_name, sql_dir in sql_dirs:
            if not sql_dir.exists():
                logger.warning(f"SQL directory not found: {sql_dir}")
                continue
            
            logger.info(f"\nRunning {layer_name} models...")
            
            # Get all .sql files, sorted
            sql_files = sorted(sql_dir.glob('**/*.sql'))
            
            for sql_file in sql_files:
                try:
                    logger.info(f"  Running {sql_file.name}...")
                    execute_sql_file(str(sql_file))
                    
                    results['models_run'] += 1
                    results['model_details'].append({
                        'layer': layer_name,
                        'file': sql_file.name,
                        'status': 'success'
                    })
                    
                    logger.info(f"  ✓ {sql_file.name}")
                
                except Exception as e:
                    logger.error(f"  ✗ {sql_file.name} failed: {e}")
                    results['models_failed'] += 1
                    results['model_details'].append({
                        'layer': layer_name,
                        'file': sql_file.name,
                        'status': 'failed',
                        'error': str(e)
                    })
        
        logger.info(f"\n✓ Ran {results['models_run']} models ({results['models_failed']} failed)")
        return results
    
    def quality_checks(self) -> Dict[str, Any]:
        """
        Phase 4: Run data quality checks.
        
        Returns:
            Quality check summary
        """
        from ravenswood.quality.checks import run_all_checks
        from ravenswood.utils.config import load_quality_config
        
        quality_config = load_quality_config()
        check_results = run_all_checks(quality_config)
        
        passed = sum(1 for r in check_results if r['passed'])
        failed = len(check_results) - passed
        
        summary = {
            'checks_run': len(check_results),
            'checks_passed': passed,
            'checks_failed': failed,
            'pass_rate_pct': round(passed * 100.0 / max(len(check_results), 1), 1),
            'critical_failures': [
                r for r in check_results 
                if not r['passed'] and r.get('tier') == 0
            ]
        }
        
        logger.info(f"\n✓ Quality checks: {passed}/{len(check_results)} passed ({summary['pass_rate_pct']}%)")
        
        if summary['critical_failures']:
            logger.warning(f"⚠️  {len(summary['critical_failures'])} Tier-0 failures!")
            for failure in summary['critical_failures']:
                logger.warning(f"  - {failure['table']}.{failure['check_name']}: {failure['message']}")
        
        return summary
    
    def finalize(self) -> Dict[str, Any]:
        """
        Phase 5: Finalize pipeline (vacuum, cleanup, reporting).
        
        Returns:
            Finalization summary
        """
        logger.info("Running VACUUM ANALYZE...")
        vacuum_analyze()
        
        # Get final row counts
        from ravenswood.utils.db import query_to_df
        
        row_counts_sql = """
            SELECT 
                schemaname || '.' || tablename as table_name,
                n_live_tup as row_count
            FROM pg_stat_user_tables
            WHERE schemaname IN ('staging', 'core', 'marts')
            ORDER BY schemaname, tablename
        """
        
        row_counts = query_to_df(row_counts_sql)
        
        summary = {
            'tables': row_counts.to_dict('records'),
            'total_rows': int(row_counts['row_count'].sum())
        }
        
        logger.info(f"✓ Database contains {summary['total_rows']:,} total rows")
        
        return summary
