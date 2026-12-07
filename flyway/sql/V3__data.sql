BEGIN;

WITH generated_orders AS MATERIALIZED (
    SELECT
        gen_random_uuid() AS id,
        'customer' || (1 + FLOOR(RANDOM() * 200)) || '@example.com'
            AS customer_email,
        (ARRAY['PENDING', 'PAID', 'SHIPPED', 'CANCELLED'])
            [1 + FLOOR(RANDOM() * 4)::int] AS status,
        NOW() - (RANDOM() * INTERVAL '30 days') AS created_at
    FROM generate_series(1, 1000)
),

generated_items AS MATERIALIZED (
    SELECT
        gen_random_uuid() AS id,
        o.id AS order_id,
        'SKU-' || LPAD(
            (1 + FLOOR(RANDOM() * 100))::text,
            4,
            '0'
        ) AS sku,
        (1 + FLOOR(RANDOM() * 5))::int AS quantity,
        ROUND((5 + RANDOM() * 195)::numeric, 2) AS unit_price
    FROM generated_orders o
    CROSS JOIN LATERAL generate_series(
        1,
        (1 + FLOOR(RANDOM() * 5))::int
    )
),

order_totals AS (
    SELECT
        order_id,
        SUM(quantity * unit_price)::numeric(12, 2) AS total_amount
    FROM generated_items
    GROUP BY order_id
),

inserted_orders AS (
    INSERT INTO orders (
        id,
        customer_email,
        total_amount,
        status,
        created_at
    )
    SELECT
        o.id,
        o.customer_email,
        t.total_amount,
        o.status,
        o.created_at
    FROM generated_orders o
    JOIN order_totals t ON t.order_id = o.id
    RETURNING id
),

inserted_items AS (
    INSERT INTO order_items (
        id,
        order_id,
        sku,
        quantity,
        unit_price
    )
    SELECT
        i.id,
        i.order_id,
        i.sku,
        i.quantity,
        i.unit_price
    FROM generated_items i
    JOIN inserted_orders o ON o.id = i.order_id
    RETURNING id
)

SELECT
    (SELECT COUNT(*) FROM inserted_orders) AS orders_created,
    (SELECT COUNT(*) FROM inserted_items) AS items_created;

COMMIT;
