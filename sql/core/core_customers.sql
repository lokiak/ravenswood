-- Core: Customers
-- Clean, deduplicated customer entity table
-- Applies normalization rules and merges from multiple sources

DROP TABLE IF EXISTS core.core_customers CASCADE;

CREATE TABLE core.core_customers AS
WITH hubspot_contacts AS (
    SELECT
        id AS source_id,
        'hubspot' AS source,
        LOWER(TRIM(email)) AS email,
        TRIM(firstname) AS first_name,
        TRIM(lastname) AS last_name,
        company AS company_name,
        -- Normalize phone: strip non-digits
        REGEXP_REPLACE(phone, '[^0-9]', '', 'g') AS phone,
        lifecyclestage AS lifecycle_stage,
        created_at,
        ROW_NUMBER() OVER (PARTITION BY LOWER(TRIM(email)) ORDER BY created_at) AS rn
    FROM staging.stg_hubspot_contacts
    WHERE email IS NOT NULL
      AND email ~ '^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'  -- Valid email
),

stripe_customers AS (
    SELECT
        id AS source_id,
        'stripe' AS source,
        LOWER(TRIM(email)) AS email,
        SPLIT_PART(name, ' ', 1) AS first_name,
        SPLIT_PART(name, ' ', 2) AS last_name,
        NULL AS company_name,
        phone AS phone,
        NULL AS lifecycle_stage,
        created_at,
        ROW_NUMBER() OVER (PARTITION BY LOWER(TRIM(email)) ORDER BY created_at) AS rn
    FROM staging.stg_stripe_customers
    WHERE email IS NOT NULL
),

-- Merge sources, HubSpot takes precedence
merged AS (
    SELECT * FROM hubspot_contacts WHERE rn = 1
    UNION ALL
    SELECT * FROM stripe_customers WHERE rn = 1
      AND email NOT IN (SELECT email FROM hubspot_contacts WHERE rn = 1)
)

SELECT
    MD5(email)::UUID AS customer_id,  -- Stable ID based on email
    email,
    first_name,
    last_name,
    COALESCE(first_name || ' ' || NULLIF(last_name, ''), first_name, email) AS full_name,
    company_name,
    phone,
    lifecycle_stage,
    source AS primary_source,
    source_id AS primary_source_id,
    created_at,
    NOW() AS updated_at
FROM merged;

-- Primary key
ALTER TABLE core.core_customers ADD PRIMARY KEY (customer_id);

-- Indexes
CREATE INDEX idx_core_customers_email ON core.core_customers(email);
CREATE INDEX idx_core_customers_created ON core.core_customers(created_at);

-- Add a comment
COMMENT ON TABLE core.core_customers IS 'Clean, deduplicated customer master table';
