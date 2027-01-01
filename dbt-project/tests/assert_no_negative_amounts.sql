-- Returns rows that fail: any order with a negative amount.
select order_id, amount_usd
from {{ ref('fct_orders') }}
where amount_usd < 0
