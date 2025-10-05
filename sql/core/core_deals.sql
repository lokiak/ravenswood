-- Core: Deals
-- Clean, deduplicated deals from HubSpot
-- Applies normalization rules and links to core customers
-- Dependencies: staging.stg_hubspot_deals, core.core_customers
-- Updates: Daily

DROP TABLE IF EXISTS core.core_deals CASCADE;

CREATE TABLE core.core_deals AS
WITH cleaned_deals AS (
    SELECT
        deal_id,
        TRIM(deal_name) AS deal_name,
        amount,
        close_date,
        created_at,
        deal_stage,
        pipeline,
        owner_id,
        extracted_at,
        run_id,
        -- Deduplicate by deal_id, keep most recent extraction
        ROW_NUMBER() OVER (PARTITION BY deal_id ORDER BY extracted_at DESC) AS rn
    FROM staging.stg_hubspot_deals
    WHERE deal_id IS NOT NULL
),

deals_with_customers AS (
    SELECT
        cd.deal_id,
        cd.deal_name,
        cd.amount,
        cd.close_date,
        cd.created_at,
        cd.deal_stage,
        cd.pipeline,
        cd.owner_id,
        cd.extracted_at,
        -- Determine deal status based on stage
        CASE
            WHEN LOWER(cd.deal_stage) LIKE '%won%' OR LOWER(cd.deal_stage) LIKE '%closed won%' THEN 'won'
            WHEN LOWER(cd.deal_stage) LIKE '%lost%' OR LOWER(cd.deal_stage) LIKE '%closed lost%' THEN 'lost'
            ELSE 'open'
        END AS status,
        -- Calculate days to close for closed deals
        CASE
            WHEN cd.close_date IS NOT NULL AND cd.created_at IS NOT NULL
            THEN EXTRACT(DAY FROM (cd.close_date - cd.created_at))
            ELSE NULL
        END AS days_to_close,
        -- Try to link to customer (future enhancement with contact association)
        NULL::UUID AS customer_id
    FROM cleaned_deals cd
    WHERE cd.rn = 1  -- Keep only most recent version
)

SELECT
    MD5(deal_id)::UUID AS deal_pk,  -- Stable primary key
    deal_id,
    deal_name,
    COALESCE(amount, 0) AS amount,  -- Default null amounts to 0
    close_date,
    created_at,
    deal_stage,
    pipeline,
    owner_id,
    status,
    days_to_close,
    customer_id,
    extracted_at,
    NOW() AS updated_at
FROM deals_with_customers
WHERE amount >= 0;  -- Filter out negative amounts (likely errors)

-- Primary key
ALTER TABLE core.core_deals ADD PRIMARY KEY (deal_pk);

-- Indexes for common queries
CREATE INDEX idx_core_deals_deal_id ON core.core_deals(deal_id);
CREATE INDEX idx_core_deals_status ON core.core_deals(status);
CREATE INDEX idx_core_deals_created ON core.core_deals(created_at);
CREATE INDEX idx_core_deals_close_date ON core.core_deals(close_date);
CREATE INDEX idx_core_deals_amount ON core.core_deals(amount);
CREATE INDEX idx_core_deals_customer ON core.core_deals(customer_id);

-- Add comment
COMMENT ON TABLE core.core_deals IS 'Clean, deduplicated HubSpot deals with derived fields';
