-- Verify that the raw dataset was correctly loaded into the staging table
-- Expected result: 9800 rows
SELECT COUNT(*) AS staging_rows
FROM superstore_staging;


-- Verify that the normalized tables were populated correctly
-- These counts confirm that the dataset was decomposed properly
SELECT
  (SELECT COUNT(*) FROM customers)    AS customers,     -- unique customers
  (SELECT COUNT(*) FROM products)     AS products,      -- unique products
  (SELECT COUNT(*) FROM orders)       AS orders,        -- unique orders
  (SELECT COUNT(*) FROM order_items)  AS order_items;   -- order lines (should equal staging rows)


/* =========================================================
PREPARE THE DATABASE FOR VISUALIZATION
========================================================= */

-- View aggregated sales by region (analytical view)
-- Useful for dashboards and regional performance analysis
SELECT *
FROM sales_by_region
ORDER BY total_sales DESC;


-- View aggregated sales by product category (analytical view)
-- Helps analyze which categories generate the most revenue
SELECT *
FROM sales_by_category
ORDER BY total_sales DESC;


-- Display the top 20 products by total sales (analytical view)
-- Used to identify best-selling products
SELECT *
FROM sales_by_product
ORDER BY total_sales DESC
LIMIT 20;


-- Calculate total sales over time (monthly trend)
-- Useful for time-series visualization
SELECT
  o.order_year,
  o.order_month,
  SUM(oi.sales) AS total_sales
FROM orders o
JOIN order_items oi
  ON oi.order_id = o.order_id
GROUP BY o.order_year, o.order_month
ORDER BY o.order_year, o.order_month;


/* =========================================================
ORDER STRUCTURE ANALYSIS
========================================================= */

-- Compute the average number of products per order
-- Shows how many items customers typically purchase per order
SELECT
  COUNT(*) AS order_lines,                                 
  COUNT(DISTINCT order_id) AS orders,                       
  ROUND(COUNT(*)::numeric / COUNT(DISTINCT order_id), 2) AS avg_products_per_order
FROM order_items;


/* =========================================================
RELATIONAL JOIN VERIFICATION
========================================================= */

-- Compute total sales by region using relational joins
-- Demonstrates how normalized tables are connected:
-- order_items -> orders -> geography -> regions
SELECT
  r.region_name,
  SUM(oi.sales) AS total_sales
FROM order_items oi
JOIN orders o
  ON oi.order_id = o.order_id
JOIN geography g
  ON o.geo_id = g.geo_id
JOIN regions r
  ON g.region_id = r.region_id
GROUP BY r.region_name
ORDER BY total_sales DESC;


-- Verify relationship between customers and orders
-- Each order should belong to a customer (customers 1 -> N orders)
SELECT
  c.customer_id,
  c.customer_name,
  o.order_id,
  o.order_date
FROM customers c
JOIN orders o
  ON c.customer_id = o.customer_id;


-- Verify relationship between orders and order_items
-- Each order can contain multiple products (orders 1 -> N order_items)
SELECT
  o.order_id,
  oi.product_id,
  oi.sales
FROM orders o
JOIN order_items oi
  ON o.order_id = oi.order_id;


-- Verify relationship between products and subcategories
-- products N -> 1 sub_categories
SELECT
  p.product_name,
  sc.sub_category_name
FROM products p
JOIN sub_categories sc
  ON p.sub_category_id = sc.sub_category_id;


-- Verify relationship between subcategories and categories
-- sub_categories N -> 1 categories
SELECT
  sc.sub_category_name,
  c.category_name
FROM sub_categories sc
JOIN categories c
  ON sc.category_id = c.category_id;


-- Verify relationship between orders and geographic locations
-- orders N -> 1 geography
SELECT
  o.order_id,
  g.city,
  g.state,
  g.country
FROM orders o
JOIN geography g
  ON o.geo_id = g.geo_id;


-- Verify relationship between geography and regions
-- geography N -> 1 regions
SELECT
  g.city,
  r.region_name
FROM geography g
JOIN regions r
  ON g.region_id = r.region_id;


/* =========================================================
FULL ANALYTICAL JOINS 
========================================================= */

-- Full join across the commercial dimension (customer + product + category)
SELECT
  o.order_id,
  c.customer_name,
  p.product_name,
  cat.category_name,
  oi.sales
FROM orders o
JOIN customers c
  ON o.customer_id = c.customer_id
JOIN order_items oi
  ON o.order_id = oi.order_id
JOIN products p
  ON oi.product_id = p.product_id
JOIN sub_categories sc
  ON p.sub_category_id = sc.sub_category_id
JOIN categories cat
  ON sc.category_id = cat.category_id;


-- Full join including geography and region (customer + product + category + region)
SELECT
  o.order_id,
  c.customer_name,
  p.product_name,
  cat.category_name,
  r.region_name,
  oi.sales
FROM orders o
JOIN customers c
  ON o.customer_id = c.customer_id
JOIN order_items oi
  ON o.order_id = oi.order_id
JOIN products p
  ON oi.product_id = p.product_id
JOIN sub_categories sc
  ON p.sub_category_id = sc.sub_category_id
JOIN categories cat
  ON sc.category_id = cat.category_id
JOIN geography g
  ON o.geo_id = g.geo_id
JOIN regions r
  ON g.region_id = r.region_id;


/* =========================================================
REFERENTIAL INTEGRITY CHECKS (MUST RETURN 0 ROWS)
========================================================= */

-- Ensures every order has a valid customer
SELECT *
FROM orders o
LEFT JOIN customers c
  ON o.customer_id = c.customer_id
WHERE c.customer_id IS NULL;


-- Ensures every order item references an existing product
SELECT *
FROM order_items oi
LEFT JOIN products p
  ON oi.product_id = p.product_id
WHERE p.product_id IS NULL;