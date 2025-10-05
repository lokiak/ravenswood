#!/usr/bin/env python3
"""
Generate HTML health report for data warehouse.

This script queries database statistics and generates a comprehensive
HTML report with table stats, freshness, and quality metrics.
"""

import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils.db import query_to_df, get_db_connection
from src.utils.logging import get_logger

logger = get_logger(__name__)


def generate_health_report():
    """Generate and save HTML health report."""

    logger.info("Generating health report")

    # Query table statistics
    stats_sql = """
        SELECT
            schemaname || '.' || tablename AS table_name,
            n_live_tup AS row_count,
            last_vacuum,
            last_analyze,
            ROUND((n_dead_tup::NUMERIC / NULLIF(n_live_tup, 0)) * 100, 2) AS dead_tuple_pct
        FROM pg_stat_user_tables
        WHERE schemaname IN ('staging', 'core', 'marts')
        ORDER BY schemaname, tablename
    """

    try:
        table_stats = query_to_df(stats_sql)
        logger.info("Fetched table statistics", table_count=len(table_stats))
    except Exception as e:
        logger.error("Failed to fetch table statistics", error=str(e))
        table_stats = None

    # Query quality check results
    quality_sql = """
        SELECT
            table_name,
            check_name,
            check_type,
            status,
            message,
            checked_at
        FROM marts.quality_check_log
        WHERE checked_at >= NOW() - INTERVAL '7 days'
        ORDER BY checked_at DESC
        LIMIT 100
    """

    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_schema = 'marts' AND table_name = 'quality_check_log')")
            table_exists = cursor.fetchone()[0]

        if table_exists:
            quality_checks = query_to_df(quality_sql)
            logger.info("Fetched quality checks", check_count=len(quality_checks))
        else:
            quality_checks = None
            logger.warning("Quality check log table does not exist yet")
    except Exception as e:
        logger.error("Failed to fetch quality checks", error=str(e))
        quality_checks = None

    # Query pipeline runs
    pipeline_sql = """
        SELECT
            run_id,
            status,
            started_at,
            completed_at,
            EXTRACT(EPOCH FROM (completed_at - started_at)) AS duration_seconds,
            records_extracted,
            records_loaded,
            checks_passed,
            checks_failed
        FROM marts.pipeline_runs
        ORDER BY started_at DESC
        LIMIT 20
    """

    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_schema = 'marts' AND table_name = 'pipeline_runs')")
            table_exists = cursor.fetchone()[0]

        if table_exists:
            pipeline_runs = query_to_df(pipeline_sql)
            logger.info("Fetched pipeline runs", run_count=len(pipeline_runs))
        else:
            pipeline_runs = None
            logger.warning("Pipeline runs table does not exist yet")
    except Exception as e:
        logger.error("Failed to fetch pipeline runs", error=str(e))
        pipeline_runs = None

    # Generate HTML
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    # Build table stats HTML
    table_stats_html = ""
    if table_stats is not None and not table_stats.empty:
        table_stats_html = table_stats.to_html(index=False, classes='data-table', border=0)
    else:
        table_stats_html = "<p>No table statistics available</p>"

    # Build quality checks HTML
    quality_checks_html = ""
    if quality_checks is not None and not quality_checks.empty:
        quality_checks_html = quality_checks.to_html(index=False, classes='data-table', border=0)
    else:
        quality_checks_html = "<p>No quality check results available</p>"

    # Build pipeline runs HTML
    pipeline_runs_html = ""
    if pipeline_runs is not None and not pipeline_runs.empty:
        pipeline_runs_html = pipeline_runs.to_html(index=False, classes='data-table', border=0)
    else:
        pipeline_runs_html = "<p>No pipeline run history available</p>"

    # Calculate summary stats
    summary_stats = ""
    if table_stats is not None and not table_stats.empty:
        total_rows = table_stats['row_count'].sum()
        total_tables = len(table_stats)
        summary_stats = f"""
        <div class="summary-cards">
            <div class="card">
                <h3>Total Tables</h3>
                <p class="metric">{total_tables}</p>
            </div>
            <div class="card">
                <h3>Total Rows</h3>
                <p class="metric">{total_rows:,}</p>
            </div>
        </div>
        """

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Ravenswood Health Report</title>
        <meta charset="UTF-8">
        <style>
            * {{
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }}
            body {{
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif;
                background: #f5f5f5;
                color: #333;
                line-height: 1.6;
            }}
            .container {{
                max-width: 1400px;
                margin: 0 auto;
                padding: 20px;
            }}
            header {{
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 40px 20px;
                text-align: center;
                border-radius: 8px;
                margin-bottom: 30px;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            }}
            h1 {{
                font-size: 2.5em;
                margin-bottom: 10px;
            }}
            .timestamp {{
                font-size: 0.9em;
                opacity: 0.9;
            }}
            .summary-cards {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                gap: 20px;
                margin-bottom: 30px;
            }}
            .card {{
                background: white;
                padding: 25px;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                text-align: center;
            }}
            .card h3 {{
                color: #666;
                font-size: 0.9em;
                text-transform: uppercase;
                margin-bottom: 10px;
            }}
            .card .metric {{
                font-size: 2em;
                font-weight: bold;
                color: #667eea;
            }}
            section {{
                background: white;
                padding: 30px;
                margin-bottom: 30px;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }}
            h2 {{
                color: #667eea;
                margin-bottom: 20px;
                padding-bottom: 10px;
                border-bottom: 2px solid #f0f0f0;
            }}
            .data-table {{
                width: 100%;
                border-collapse: collapse;
                margin-top: 20px;
            }}
            .data-table th {{
                background: #667eea;
                color: white;
                padding: 12px;
                text-align: left;
                font-weight: 600;
            }}
            .data-table td {{
                padding: 12px;
                border-bottom: 1px solid #f0f0f0;
            }}
            .data-table tr:hover {{
                background: #f9f9f9;
            }}
            footer {{
                text-align: center;
                padding: 20px;
                color: #666;
                font-size: 0.9em;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <header>
                <h1>🏥 Ravenswood Data Health Report</h1>
                <p class="timestamp">Generated: {timestamp}</p>
            </header>

            {summary_stats}

            <section>
                <h2>📊 Table Statistics</h2>
                {table_stats_html}
            </section>

            <section>
                <h2>✅ Recent Quality Checks</h2>
                {quality_checks_html}
            </section>

            <section>
                <h2>🚀 Pipeline Run History</h2>
                {pipeline_runs_html}
            </section>

            <footer>
                <p>Ravenswood Analytics Toolkit | Data Quality Monitoring</p>
            </footer>
        </div>
    </body>
    </html>
    """

    # Save report
    report_date = datetime.now().strftime('%Y%m%d')
    output_path = Path(f"data/reports/health_report_{report_date}.html")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)

    logger.info("Health report saved", path=str(output_path))
    print(f"\n✓ Health report generated: {output_path}")
    print(f"  Open in browser: file://{output_path.absolute()}")


if __name__ == '__main__':
    try:
        generate_health_report()
    except Exception as e:
        logger.error("Failed to generate health report", error=str(e))
        print(f"\n✗ Error: {e}")
        sys.exit(1)
