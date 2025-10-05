#!/usr/bin/env python3
"""
Main pipeline execution script.
Run this to execute the full data pipeline.
"""

import sys
import json
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.pipeline import Pipeline
from src.utils.logging import get_logger, setup_logging

# Setup logging
setup_logging()
logger = get_logger(__name__)


def main():
    """Run the pipeline."""
    logger.info("=" * 70)
    logger.info("RAVENSWOOD DATA PIPELINE")
    logger.info("=" * 70)
    
    try:
        # Initialize pipeline
        pipeline = Pipeline()
        
        # Run pipeline
        summary = pipeline.run()
        
        # Save summary
        reports_dir = Path('data/reports')
        reports_dir.mkdir(parents=True, exist_ok=True)
        
        summary_file = reports_dir / f"pipeline_run_{summary['run_id']}.json"
        with open(summary_file, 'w') as f:
            json.dump(summary, f, indent=2, default=str)
        
        logger.info(f"\n✓ Pipeline summary saved: {summary_file}")
        
        # Print summary
        print("\n" + "=" * 70)
        print("PIPELINE SUMMARY")
        print("=" * 70)
        print(f"Run ID:       {summary['run_id']}")
        print(f"Status:       {summary['status']}")
        print(f"Duration:     {summary['duration_seconds']:.1f}s")
        print()
        
        # Extract stats
        extract = summary['phases'].get('extract', {})
        print(f"Extract:      {extract.get('total_records', 0):,} records from {extract.get('sources_succeeded', 0)} sources")
        
        # Stage stats
        stage = summary['phases'].get('stage', {})
        print(f"Stage:        {stage.get('total_rows', 0):,} rows to {stage.get('tables_loaded', 0)} tables")
        
        # Transform stats
        transform = summary['phases'].get('transform', {})
        print(f"Transform:    {transform.get('models_run', 0)} models run")
        
        # Quality stats
        quality = summary['phases'].get('quality', {})
        print(f"Quality:      {quality.get('checks_passed', 0)}/{quality.get('checks_run', 0)} checks passed ({quality.get('pass_rate_pct', 0)}%)")
        
        print("=" * 70)
        
        # Exit code based on status
        if summary['status'] == 'success':
            if quality.get('checks_failed', 0) > 0:
                logger.warning("\n⚠️  Pipeline completed with quality check failures")
                return 1  # Warning exit code
            else:
                logger.info("\n✓ Pipeline completed successfully")
                return 0
        else:
            logger.error(f"\n✗ Pipeline failed: {summary.get('error')}")
            return 2
    
    except KeyboardInterrupt:
        logger.warning("\n⚠️  Pipeline interrupted by user")
        return 130
    
    except Exception as e:
        logger.error(f"\n✗ Pipeline error: {e}", exc_info=True)
        return 1


if __name__ == '__main__':
    sys.exit(main())
