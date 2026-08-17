-- Largest companies by raw complaint volume.
-- IMPORTANT: raw volume is not market-share normalized.
SELECT *
FROM v_company_summary_enhanced
ORDER BY complaints DESC
LIMIT 50;

-- Companies with meaningful volume and lower response timeliness
SELECT
    company,
    complaints,
    timely_response_rate,
    narrative_rate
FROM v_company_summary_enhanced
WHERE complaints >= 1000
ORDER BY timely_response_rate ASC, complaints DESC
LIMIT 50;
