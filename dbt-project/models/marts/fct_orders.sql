-- One row per order. Only completed orders count towards recognised revenue.
select
    order_id,
    customer_id,
    order_date,
    order_status,
    amount_usd,
    case when order_status = 'completed' then amount_usd else 0 end as recognised_revenue_usd
from {{ ref('stg_orders') }}
