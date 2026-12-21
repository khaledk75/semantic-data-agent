select
    customer_id,
    trim(customer_name) as customer_name,
    trim(city) as city
from {{ source('raw', 'customers') }}