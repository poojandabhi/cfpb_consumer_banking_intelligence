SELECT COUNT(*) AS rows FROM complaints;

SELECT COUNT(*) - COUNT(DISTINCT complaint_id) AS duplicate_complaint_ids
FROM complaints;

SELECT
    MIN(date_received) AS min_date,
    MAX(date_received) AS max_date
FROM complaints;

SELECT
    COUNT(*) FILTER (WHERE product IS NULL) AS missing_product,
    COUNT(*) FILTER (WHERE issue IS NULL) AS missing_issue,
    COUNT(*) FILTER (WHERE company IS NULL) AS missing_company
FROM complaints;
