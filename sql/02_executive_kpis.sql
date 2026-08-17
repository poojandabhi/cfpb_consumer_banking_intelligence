SELECT
    COUNT(*) AS complaints,
    COUNT(DISTINCT company) AS companies,
    COUNT(DISTINCT product) AS products,
    AVG(CASE WHEN is_timely_response THEN 1.0 ELSE 0.0 END) AS timely_response_rate,
    AVG(CASE WHEN has_narrative THEN 1.0 ELSE 0.0 END) AS narrative_rate
FROM complaints;

SELECT *
FROM v_monthly_complaints
ORDER BY month DESC
LIMIT 24;
