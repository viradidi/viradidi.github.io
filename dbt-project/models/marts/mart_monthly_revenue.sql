-- Monthly order volume and recognised revenue, for the reporting layer.
select
    year(order_date)                       as order_year,
    month(order_date)                      as order_month,
    count(*)                               as order_count,
    count(distinct customer_id)            as active_customers,
    sum(recognised_revenue_usd)            as recognised_revenue_usd
from {{ ref('fct_orders') }}
group by year(order_date), month(order_date)
