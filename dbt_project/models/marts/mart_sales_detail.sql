select
    f.order_line_id,
    f.order_id,
    f.order_date,
    {{ dbt.date_trunc('month', 'f.order_date') }} as order_month,

    c.customer_id,
    c.customer_name,
    c.city,

    p.product_id,
    p.product_name,
    p.category,

    f.status,
    f.revenue,
    f.units_sold

from {{ ref('fct_sales') }} f

inner join {{ ref('dim_customers') }} c
    on f.customer_id = c.customer_id

inner join {{ ref('dim_products') }} p
    on f.product_id = p.product_id