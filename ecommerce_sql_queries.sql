-- -----------------------------------------------------------------------------
-- Task 3: SQL for Data Analysis
-- Objective: Use SQL queries to extract and analyze data from the uploaded CSV files.
-- Tables are named after the CSV files (e.g., olist_orders_dataset).
 -----------------------------------------------------------------------------

-- =============================================================================
-- Query 1: Sales Performance by Product Category (Top 5 Revenue)
-- Concepts: SELECT, SUM, GROUP BY, INNER JOIN (multiple), ORDER BY, LIMIT
-- =============================================================================
SELECT
    t.product_category_name_english AS category,
    SUM(i.price + i.freight_value) AS total_revenue
FROM
    olist_order_items_dataset AS i
INNER JOIN
    olist_products_dataset AS p ON i.product_id = p.product_id
INNER JOIN
    product_category_name_translation AS t ON p.product_category_name = t.product_category_name
GROUP BY
    category
ORDER BY
    total_revenue DESC
LIMIT 5;

--------------------------------------------------------------------------------

-- =============================================================================
-- Query 2: Average Review Score per Customer State
-- Concepts: SELECT, AVG, GROUP BY, INNER JOIN (multiple), ORDER BY
-- =============================================================================
SELECT
    c.customer_state AS state,
    AVG(r.review_score) AS average_review_score,
    COUNT(r.order_id) AS total_reviewed_orders
FROM
    olist_order_reviews_dataset AS r
INNER JOIN
    olist_orders_dataset AS o ON r.order_id = o.order_id
INNER JOIN
    olist_customers_dataset AS c ON o.customer_id = c.customer_id
GROUP BY
    state
ORDER BY
    average_review_score DESC, total_reviewed_orders DESC;

--------------------------------------------------------------------------------

-- =============================================================================
-- Query 3: Orders with Multiple Payment Types
-- Concepts: SELECT, GROUP BY, HAVING, COUNT(DISTINCT)
-- (This uses the GROUP BY/HAVING clause to achieve a subquery-like result.)
-- =============================================================================
SELECT
    order_id,
    COUNT(DISTINCT payment_type) AS distinct_payment_types
FROM
    olist_order_payments_dataset
GROUP BY
    order_id
HAVING
    distinct_payment_types > 1;

--------------------------------------------------------------------------------

-- =============================================================================
-- Query 4: Create a View for Monthly Sales Analysis
-- Concepts: CREATE VIEW, JOIN, Aggregate Function, Date Functions (SQLite: strftime)
-- =============================================================================

-- 4.a: Create the View to calculate individual order sales and month
CREATE VIEW Monthly_Order_Sales AS
SELECT
    -- Extract Year and Month for grouping (strftime is SQLite's date function)
    strftime('%Y-%m', o.order_purchase_timestamp) AS order_year_month,
    o.order_id,
    SUM(p.payment_value) AS total_order_value
FROM
    olist_orders_dataset AS o
INNER JOIN
    olist_order_payments_dataset AS p ON o.order_id = p.order_id
GROUP BY
    o.order_id, order_year_month;

-- 4.b: Query the newly created View for total monthly sales
SELECT
    order_year_month,
    SUM(total_order_value) AS total_monthly_sales
FROM
    Monthly_Order_Sales
GROUP BY
    order_year_month
ORDER BY
    order_year_month;

--------------------------------------------------------------------------------

-- =============================================================================
-- Query 5: Optimization - Creating Indexes
-- Objective: Create indexes to optimize the joins and grouping used in Query 1
-- Concepts: CREATE INDEX
-- =============================================================================

-- Index 1: On the product_id foreign key in the order_items table for joining
CREATE INDEX idx_items_product_id ON olist_order_items_dataset (product_id);

-- Index 2: Composite index on the products table for joining and linking to translation
CREATE INDEX idx_products_join ON olist_products_dataset (product_id, product_category_name);

-- Index 3: Composite index on the translation table for joining and result display
CREATE INDEX idx_translation_category ON product_category_name_translation (product_category_name, product_category_name_english);