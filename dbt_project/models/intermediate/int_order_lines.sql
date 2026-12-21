select
    order_line_id,
    order_id,
    order_date,
    customer_id,
    product_id,
    quantity,
    unit_price,
    status,

    quantity * unit_price as line_amount,

    case
        when status = 'COMPLETED'
        then quantity * unit_price
        else 0
    end as revenue,

    case
        when status = 'COMPLETED'
        then quantity
        else 0
    end as units_sold

from {{ ref('stg_orders') }}