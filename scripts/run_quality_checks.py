#!/usr/bin/env python3
"""
Run data quality checks independently.
"""

import sys
import json
from pathlib import Path
from datetime import datetime
from tabulate import tabulate

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.quality.checks import run_all_checks
from src.utils.config import load_quality_config
from src.utils.logging import get_logger, setup_logging

# Setup logging
setup_logging()
logger = get_logger(__name__)


def main():
    """Run quality checks."""
    logger.info("=" * 70)
    logger.info("RAVENSWOOD QUALITY CHECKS")
    logger.info("=" * 70)
    
    try:
        # Load config
        quality_config = load_quality_config()
        
        # Run checks
        logger.info("\nRunning quality checks...")
        results = run_all_checks(quality_config)
        
        # Analyze results
        passed = [r for r in results if r['passed']]
        failed = [r for r in results if not r['passed']]
        
        tier_0_failed = [r for r in failed if r.get('tier') == 0]
        tier_1_failed = [r for r in failed if r.get('tier') == 1]
        
        # Print summary table
        print("\n" + "=" * 70)
        print("QUALITY CHECK RESULTS")
        print("=" * 70)
        
        summary_data = [
            ["Total Checks", len(results)],
            ["Passed", f"{len(passed)} ({len(passed)*100.0/max(len(results),1):.1f}%)"],
            ["Failed", len(failed)],
            ["  - Tier-0 (Critical)", len(tier_0_failed)],
            ["  - Tier-1 (Important)", len(tier_1_failed)],
        ]
        
        print(tabulate(summary_data, tablefmt="simple"))
        
        # Print failed checks in detail
        if failed:
            print("\n" + "=" * 70)
            print("FAILED CHECKS")
            print("=" * 70)
            
            for check in failed:
                tier = check.get('tier', '?')
                table = check.get('table', 'unknown')
                check_name = check.get('check_name', 'unknown')
                message = check.get('message', '')
                
                tier_label = f"Tier-{tier}" if tier != '?' else "Unknown"
                
                print(f"\n[{tier_label}] {table}.{check_name}")
                print(f"  {message}")
                
                # Print details if available
                details = check.get('details', {})
                if details:
                    for key, value in details.items():
                        if key not in ['timestamp']:
                            print(f"  {key}: {value}")
        
        # Save results to file
        reports_dir = Path('data/reports')
        reports_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        results_file = reports_dir / f"quality_checks_{timestamp}.json"
        
        with open(results_file, 'w') as f:
            json.dump({
                'timestamp': datetime.now().isoformat(),
                'summary': {
                    'total': len(results),
                    'passed': len(passed),
                    'failed': len(failed),
                    'tier_0_failed': len(tier_0_failed),
                    'tier_1_failed': len(tier_1_failed)
                },
                'results': results
            }, f, indent=2, default=str)
        
        logger.info(f"\n✓ Results saved: {results_file}")
        
        print("\n" + "=" * 70)
        
        # Exit code based on failures
        if tier_0_failed:
            logger.error(f"✗ {len(tier_0_failed)} CRITICAL (Tier-0) checks failed!")
            return 2
        elif failed:
            logger.warning(f"⚠️  {len(failed)} checks failed (non-critical)")
            return 1
        else:
            logger.info("✓ All quality checks passed!")
            return 0
    
    except Exception as e:
        logger.error(f"✗ Quality checks failed: {e}", exc_info=True)
        return 1


if __name__ == '__main__':
    sys.exit(main())
