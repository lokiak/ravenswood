-- Core: Transactions
-- Clean, deduplicated transactions from Stripe charges
-- Normalizes amounts and links to core customers
-- Dependencies: staging.stg_stripe_charges, core.core_customers
-- Updates: Daily

DROP TABLE IF EXISTS core.core_transactions CASCADE;

CREATE TABLE core.core_transactions AS
WITH cleaned_charges AS (
    SELECT
        charge_id,
        amount,
        amount_refunded,
        currency,
        status,
        customer_id AS stripe_customer_id,
        description,
        receipt_email,
        created_at,
        paid,
        refunded,
        failure_code,
        failure_message,
        extracted_at,
        run_id,
        -- Deduplicate by charge_id, keep most recent extraction
        ROW_NUMBER() OVER (PARTITION BY charge_id ORDER BY extracted_at DESC) AS rn
    FROM staging.stg_stripe_charges
    WHERE charge_id IS NOT NULL
),

charges_with_customers AS (
    SELECT
        cc.charge_id,
        cc.amount,
        cc.amount_refunded,
        COALESCE(cc.amount - cc.amount_refunded, cc.amount) AS net_amount,
        UPPER(cc.currency) AS currency,
        cc.status,
        cc.stripe_customer_id,
        cc.description,
        cc.receipt_email,
        cc.created_at,
        cc.paid,
        cc.refunded,
        cc.failure_code,
        cc.failure_message,
        cc.extracted_at,
        -- Link to core customer via Stripe customer ID or email
        COALESCE(
            cust_by_id.customer_id,
            cust_by_email.customer_id
        ) AS customer_id
    FROM cleaned_charges cc
    LEFT JOIN core.core_customers cust_by_id
        ON cust_by_id.primary_source = 'stripe'
        AND cust_by_id.primary_source_id = cc.stripe_customer_id
    LEFT JOIN core.core_customers cust_by_email
        ON cust_by_email.email = LOWER(TRIM(cc.receipt_email))
    WHERE cc.rn = 1  -- Keep only most recent version
)

SELECT
    MD5(charge_id)::UUID AS transaction_pk,  -- Stable primary key
    charge_id AS transaction_id,
    customer_id,
    stripe_customer_id,
    amount,
    amount_refunded,
    net_amount,
    currency,
    status,
    -- Classify transaction outcome
    CASE
        WHEN status = 'succeeded' AND NOT refunded THEN 'completed'
        WHEN status = 'succeeded' AND refunded THEN 'refunded'
        WHEN status = 'failed' THEN 'failed'
        WHEN status = 'pending' THEN 'pending'
        ELSE 'unknown'
    END AS outcome,
    description,
    receipt_email,
    created_at,
    paid,
    refunded,
    failure_code,
    failure_message,
    extracted_at,
    NOW() AS updated_at
FROM charges_with_customers
WHERE amount > 0  -- Filter out zero-amount charges
  AND status IS NOT NULL;

-- Primary key
ALTER TABLE core.core_transactions ADD PRIMARY KEY (transaction_pk);

-- Indexes for common queries
CREATE INDEX idx_core_transactions_id ON core.core_transactions(transaction_id);
CREATE INDEX idx_core_transactions_customer ON core.core_transactions(customer_id);
CREATE INDEX idx_core_transactions_status ON core.core_transactions(status);
CREATE INDEX idx_core_transactions_outcome ON core.core_transactions(outcome);
CREATE INDEX idx_core_transactions_created ON core.core_transactions(created_at);
CREATE INDEX idx_core_transactions_amount ON core.core_transactions(net_amount);

-- Add comment
COMMENT ON TABLE core.core_transactions IS 'Clean, deduplicated Stripe charges linked to customers';
