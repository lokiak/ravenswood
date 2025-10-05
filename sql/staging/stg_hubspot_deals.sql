-- Staging: HubSpot Deals
-- Raw HubSpot deals data with minimal transformation
-- Just type casting and column selection

CREATE TABLE IF NOT EXISTS staging.stg_hubspot_deals AS
SELECT
    id::VARCHAR AS deal_id,
    dealname::VARCHAR AS deal_name,
    NULLIF(amount, '')::NUMERIC AS amount,
    TO_TIMESTAMP(NULLIF(closedate, '')::BIGINT / 1000) AS close_date,
    TO_TIMESTAMP(NULLIF(createdate, '')::BIGINT / 1000) AS created_at,
    dealstage::VARCHAR AS deal_stage,
    pipeline::VARCHAR AS pipeline,
    hubspot_owner_id::VARCHAR AS owner_id,
    _extracted_at::TIMESTAMPTZ AS extracted_at,
    _run_id::VARCHAR AS run_id
FROM staging.stg_hubspot_deals_raw
WHERE id IS NOT NULL;

-- Create index for faster lookups
CREATE INDEX IF NOT EXISTS idx_stg_hubspot_deals_id 
ON staging.stg_hubspot_deals(deal_id);

CREATE INDEX IF NOT EXISTS idx_stg_hubspot_deals_created 
ON staging.stg_hubspot_deals(created_at);