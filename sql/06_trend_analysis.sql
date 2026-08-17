SELECT
    month,
    complaints,
    mom_growth_rate,
    yoy_growth_rate,
    timely_response_rate,
    narrative_rate
FROM v_monthly_trend
ORDER BY month DESC
LIMIT 36;

SELECT
    year,
    product,
    complaints,
    yoy_growth_rate
FROM v_yearly_product
WHERE prior_year_complaints >= 1000
ORDER BY year DESC, yoy_growth_rate DESC;
