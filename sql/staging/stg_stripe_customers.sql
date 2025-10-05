-- Staging: Stripe Customers
-- Raw Stripe customer data with minimal transformation
-- Just type casting and column selection
-- Dependencies: None
-- Updates: Daily

CREATE TABLE IF NOT EXISTS staging.stg_stripe_customers AS
SELECT
    id::VARCHAR AS customer_id,
    email::VARCHAR AS email,
    name::VARCHAR AS name,
    phone::VARCHAR AS phone,
    description::VARCHAR AS description,
    TO_TIMESTAMP(created::BIGINT) AS created_at,
    balance::NUMERIC / 100.0 AS balance,  -- Convert cents to dollars
    currency::VARCHAR AS currency,
    delinquent::BOOLEAN AS delinquent,
    address_city::VARCHAR AS city,
    address_country::VARCHAR AS country,
    address_line1::VARCHAR AS address_line1,
    address_postal_code::VARCHAR AS postal_code,
    address_state::VARCHAR AS state,
    _extracted_at::TIMESTAMPTZ AS extracted_at,
    _run_id::VARCHAR AS run_id
FROM staging.stg_stripe_customers_raw
WHERE id IS NOT NULL;

-- Create indexes for faster lookups
CREATE INDEX IF NOT EXISTS idx_stg_stripe_customers_id
ON staging.stg_stripe_customers(customer_id);

CREATE INDEX IF NOT EXISTS idx_stg_stripe_customers_email
ON staging.stg_stripe_customers(email);

CREATE INDEX IF NOT EXISTS idx_stg_stripe_customers_created
ON staging.stg_stripe_customers(created_at);

-- Add comment
COMMENT ON TABLE staging.stg_stripe_customers IS 'Stripe customers with minimal transformation';
