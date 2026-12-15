-- 1. Overall Sales Performance
SELECT
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_id) AS total_customers,
    ROUND(SUM(price), 2) AS total_revenue,
    ROUND(SUM(freight_value), 2) AS total_freight
FROM sales
WHERE order_status = 'delivered';


-- 2. Monthly Revenue Trend
SELECT
    order_month,
    ROUND(SUM(price), 2) AS monthly_revenue,
    COUNT(DISTINCT order_id) AS total_orders
FROM sales
WHERE order_status = 'delivered'
GROUP BY order_month
ORDER BY order_month;


-- 3. Top 10 Product Categories
SELECT
    category,
    ROUND(SUM(price), 2) AS total_revenue,
    COUNT(*) AS items_sold
FROM sales
WHERE order_status = 'delivered'
GROUP BY category
ORDER BY total_revenue DESC
LIMIT 10;


-- 4. Top 10 Products
SELECT
    product_id,
    category,
    ROUND(SUM(price), 2) AS total_revenue,
    COUNT(*) AS items_sold
FROM sales
WHERE order_status = 'delivered'
GROUP BY product_id, category
ORDER BY total_revenue DESC
LIMIT 10;


-- 5. Top 10 Customers
SELECT
    customer_id,
    customer_state,
    ROUND(SUM(price), 2) AS total_spent,
    COUNT(DISTINCT order_id) AS orders_placed
FROM sales
WHERE order_status = 'delivered'
GROUP BY customer_id, customer_state
ORDER BY total_spent DESC
LIMIT 10;


-- 6. Product Ranking Within Each Category
SELECT
    product_id,
    category,
    total_revenue,
    items_sold,
    RANK() OVER (
        PARTITION BY category
        ORDER BY total_revenue DESC
    ) AS category_rank
FROM (
    SELECT
        product_id,
        category,
        SUM(price) AS total_revenue,
        COUNT(*) AS items_sold
    FROM sales
    WHERE order_status = 'delivered'
    GROUP BY product_id, category
) product_sales
ORDER BY category, category_rank;
