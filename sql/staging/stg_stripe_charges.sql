-- Staging: Stripe Charges
-- Raw Stripe charges data with minimal transformation
-- Convert cents to dollars, type casting
-- Dependencies: None
-- Updates: Daily

CREATE TABLE IF NOT EXISTS staging.stg_stripe_charges AS
SELECT
    id::VARCHAR AS charge_id,
    amount::NUMERIC / 100.0 AS amount,  -- Convert cents to dollars
    amount_refunded::NUMERIC / 100.0 AS amount_refunded,
    currency::VARCHAR AS currency,
    status::VARCHAR AS status,
    customer::VARCHAR AS customer_id,
    description::VARCHAR AS description,
    receipt_email::VARCHAR AS receipt_email,
    TO_TIMESTAMP(created::BIGINT) AS created_at,
    paid::BOOLEAN AS paid,
    refunded::BOOLEAN AS refunded,
    failure_code::VARCHAR AS failure_code,
    failure_message::VARCHAR AS failure_message,
    _extracted_at::TIMESTAMPTZ AS extracted_at,
    _run_id::VARCHAR AS run_id
FROM staging.stg_stripe_charges_raw
WHERE id IS NOT NULL;

-- Create indexes for faster lookups
CREATE INDEX IF NOT EXISTS idx_stg_stripe_charges_id
ON staging.stg_stripe_charges(charge_id);

CREATE INDEX IF NOT EXISTS idx_stg_stripe_charges_customer
ON staging.stg_stripe_charges(customer_id);

CREATE INDEX IF NOT EXISTS idx_stg_stripe_charges_created
ON staging.stg_stripe_charges(created_at);

CREATE INDEX IF NOT EXISTS idx_stg_stripe_charges_status
ON staging.stg_stripe_charges(status);

-- Add comment
COMMENT ON TABLE staging.stg_stripe_charges IS 'Stripe charges with minimal transformation';
