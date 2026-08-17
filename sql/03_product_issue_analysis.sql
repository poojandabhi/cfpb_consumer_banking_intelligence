-- Largest product categories
SELECT *
FROM v_product_summary
ORDER BY complaints DESC;

-- Largest product/issue combinations
SELECT
    product,
    issue,
    complaints,
    timely_response_rate,
    narrative_rate
FROM v_issue_summary
ORDER BY complaints DESC
LIMIT 50;

-- Fastest-growing issue combinations in the latest complete month
WITH latest AS (
    SELECT MAX(month) AS month
    FROM v_emerging_issue_monthly
)
SELECT
    e.month,
    e.product,
    e.issue,
    e.complaints,
    e.prior_month_complaints,
    e.mom_change,
    e.mom_growth_rate
FROM v_emerging_issue_monthly e
JOIN latest l ON e.month = l.month
WHERE e.complaints >= 100
  AND e.prior_month_complaints >= 100
ORDER BY e.mom_growth_rate DESC
LIMIT 30;
