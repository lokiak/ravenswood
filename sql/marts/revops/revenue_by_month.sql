-- Marts: Monthly Revenue
-- Monthly revenue rollup for executive dashboards
-- Includes MoM growth and 3-month moving average

DROP TABLE IF EXISTS marts.revenue_by_month CASCADE;

CREATE TABLE marts.revenue_by_month AS
WITH monthly_revenue AS (
    SELECT
        DATE_TRUNC('month', transaction_date) AS month,
        COUNT(DISTINCT customer_id) AS customer_count,
        COUNT(*) AS transaction_count,
        SUM(amount) AS revenue_total,
        AVG(amount) AS revenue_avg,
        PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY amount) AS revenue_median
    FROM core.transactions
    WHERE status = 'succeeded'
      AND amount > 0
    GROUP BY 1
),

with_growth AS (
    SELECT
        month,
        customer_count,
        transaction_count,
        revenue_total,
        revenue_avg,
        revenue_median,
        
        -- Month-over-month growth
        LAG(revenue_total) OVER (ORDER BY month) AS revenue_prev_month,
        (revenue_total - LAG(revenue_total) OVER (ORDER BY month)) / 
            NULLIF(LAG(revenue_total) OVER (ORDER BY month), 0) * 100 AS revenue_growth_pct,
        
        -- 3-month moving average
        AVG(revenue_total) OVER (
            ORDER BY month 
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ) AS revenue_ma3,
        
        -- Year-over-year (if enough history)
        LAG(revenue_total, 12) OVER (ORDER BY month) AS revenue_yoy,
        
        -- Running total
        SUM(revenue_total) OVER (ORDER BY month) AS revenue_cumulative
    FROM monthly_revenue
)

SELECT
    month,
    customer_count,
    transaction_count,
    ROUND(revenue_total, 2) AS revenue_total,
    ROUND(revenue_avg, 2) AS revenue_avg,
    ROUND(revenue_median, 2) AS revenue_median,
    ROUND(revenue_prev_month, 2) AS revenue_prev_month,
    ROUND(revenue_growth_pct, 2) AS revenue_growth_pct,
    ROUND(revenue_ma3, 2) AS revenue_ma3,
    ROUND(revenue_yoy, 2) AS revenue_yoy,
    ROUND(revenue_cumulative, 2) AS revenue_cumulative,
    NOW() AS updated_at
FROM with_growth
ORDER BY month DESC;

-- Index for dashboard queries
CREATE INDEX idx_revenue_by_month_month ON marts.revenue_by_month(month DESC);

-- Comment
COMMENT ON TABLE marts.revenue_by_month IS 'Monthly revenue rollup with growth metrics for dashboards';
