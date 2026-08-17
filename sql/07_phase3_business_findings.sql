-- Latest complete month
SELECT * FROM v_data_cutoff;

-- Complaint trend excluding partial current month
SELECT *
FROM v_monthly_trend_complete
ORDER BY month DESC
LIMIT 24;

-- Harmonized product families
SELECT *
FROM v_product_family_summary
ORDER BY complaints DESC;

-- Population-normalized geographic comparison
SELECT
    state,
    state_name,
    population,
    complaints_last_12m,
    complaints_per_100k_last_12m,
    timely_response_rate
FROM v_state_population_normalized
WHERE population >= 100000
ORDER BY complaints_per_100k_last_12m DESC;

-- Emerging issues using the latest COMPLETE month only
SELECT *
FROM v_latest_complete_month_issue_growth
WHERE complaints >= 100
  AND prior_month_complaints >= 100
ORDER BY mom_growth_rate DESC
LIMIT 50;
