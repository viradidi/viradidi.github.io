-- Deduplicate re-delivered orders (keep the latest load) and standardise types and status values.
with ranked as (
    select
        order_id,
        customer_id,
        cast(order_date as date)        as order_date,
        lower(trim(status))             as order_status,
        cast(amount as decimal(10, 2))  as amount_usd,
        cast(loaded_at as timestamp)    as loaded_at,
        row_number() over (
            partition by order_id
            order by loaded_at desc
        ) as row_num
    from {{ ref('raw_orders') }}
)

select
    order_id,
    customer_id,
    order_date,
    order_status,
    amount_usd,
    loaded_at
from ranked
where row_num = 1
