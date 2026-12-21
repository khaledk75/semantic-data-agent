select
    order_line_id,
    order_id,
    order_date,
    customer_id,
    product_id,
    quantity,
    unit_price,
    status,
    line_amount,
    revenue,
    units_sold
from {{ ref('int_order_lines') }}