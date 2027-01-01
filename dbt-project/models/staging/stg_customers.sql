select
    customer_id,
    trim(customer_name)       as customer_name,
    upper(trim(country_code)) as country_code,
    cast(signup_date as date) as signup_date
from {{ ref('raw_customers') }}
