# Data Dictionary

The curated layer will retain the following core fields from the CFPB Consumer Complaint Database:

- complaint_id
- date_received
- product
- sub_product
- issue
- sub_issue
- consumer_complaint_narrative
- company_public_response
- company
- state
- zip_code
- tags
- submitted_via
- date_sent_to_company
- company_response_to_consumer
- timely_response

Derived fields will include:

- received_year
- received_quarter
- received_month
- received_month_start
- days_to_send
- has_narrative
- is_timely_response
- product_issue_key
