-- Staging: HubSpot Contacts
-- Raw HubSpot contacts data with minimal transformation
-- Just type casting and column selection

CREATE TABLE IF NOT EXISTS staging.stg_hubspot_contacts AS
SELECT
    id::VARCHAR AS contact_id,
    email::VARCHAR AS email,
    firstname::VARCHAR AS firstname,
    lastname::VARCHAR AS lastname,
    company::VARCHAR AS company,
    phone::VARCHAR AS phone,
    lifecyclestage::VARCHAR AS lifecyclestage,
    TO_TIMESTAMP(NULLIF(createdate, '')::BIGINT / 1000) AS created_at,
    TO_TIMESTAMP(NULLIF(lastmodifieddate, '')::BIGINT / 1000) AS last_modified_at,
    hubspot_owner_id::VARCHAR AS owner_id,
    _extracted_at::TIMESTAMPTZ AS extracted_at,
    _run_id::VARCHAR AS run_id
FROM staging.stg_hubspot_contacts_raw
WHERE id IS NOT NULL;

-- Create index for faster lookups
CREATE INDEX IF NOT EXISTS idx_stg_hubspot_contacts_id
ON staging.stg_hubspot_contacts(contact_id);

CREATE INDEX IF NOT EXISTS idx_stg_hubspot_contacts_email
ON staging.stg_hubspot_contacts(email);

CREATE INDEX IF NOT EXISTS idx_stg_hubspot_contacts_created
ON staging.stg_hubspot_contacts(created_at);
