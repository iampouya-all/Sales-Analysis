-- 1. Overall KPIs
SELECT ROUND(SUM(sales)) AS total_sales, ROUND(SUM(profit)) AS total_profit,
       COUNT(DISTINCT order_id) AS orders,
       ROUND(100.0 * SUM(profit) / SUM(sales), 1) AS margin_pct
FROM sales;

-- 2. Sales and profit by category
SELECT category, ROUND(SUM(sales)) AS sales, ROUND(SUM(profit)) AS profit
FROM sales GROUP BY category ORDER BY sales DESC;

-- 3. Sub-categories that lose money
SELECT sub_category, ROUND(SUM(profit)) AS profit
FROM sales GROUP BY sub_category HAVING SUM(profit) < 0 ORDER BY profit;

-- 4. Performance by region
SELECT region, ROUND(SUM(sales)) AS sales,
       ROUND(100.0 * SUM(profit) / SUM(sales), 1) AS margin_pct
FROM sales GROUP BY region ORDER BY sales DESC;

-- 5. Effect of discount on profit
SELECT CASE WHEN discount = 0 THEN '1) no discount'
            WHEN discount <= 0.2 THEN '2) up to 20%'
            ELSE '3) over 20%' END AS discount_group,
       COUNT(*) AS rows_count, ROUND(SUM(profit)) AS profit
FROM sales GROUP BY discount_group ORDER BY discount_group;

-- 6. Top 10 customers (JOIN)
SELECT c.customer_name, c.segment, ROUND(SUM(s.sales)) AS sales
FROM sales s JOIN customers c ON s.customer_id = c.customer_id
GROUP BY c.customer_id, c.customer_name, c.segment ORDER BY SUM(s.sales) DESC LIMIT 10;

-- 7. Sales by segment (JOIN)
SELECT c.segment, ROUND(SUM(s.sales)) AS sales, ROUND(SUM(s.profit)) AS profit
FROM sales s JOIN customers c ON s.customer_id = c.customer_id
GROUP BY c.segment ORDER BY sales DESC;

-- 8. Yearly growth (CTE + LAG)
WITH yearly AS (
    SELECT strftime('%Y', order_date) AS year, SUM(sales) AS sales
    FROM sales GROUP BY year
)
SELECT year, ROUND(sales) AS sales,
       ROUND(100.0 * (sales - LAG(sales) OVER (ORDER BY year))
             / LAG(sales) OVER (ORDER BY year), 1) AS growth_pct
FROM yearly ORDER BY year;

-- 9. Top 3 products in each category (window function)
WITH product_sales AS (
    SELECT category, product_id, MIN(product_name) AS product_name, SUM(sales) AS sales
    FROM sales GROUP BY category, product_id
), ranked AS (
    SELECT *, RANK() OVER (PARTITION BY category ORDER BY sales DESC) AS position
    FROM product_sales
)
SELECT category, position, product_name, ROUND(sales) AS sales
FROM ranked WHERE position <= 3 ORDER BY category, position;

-- 10. Monthly running total
WITH monthly AS (
    SELECT strftime('%Y-%m', order_date) AS month, SUM(sales) AS sales
    FROM sales GROUP BY month
)
SELECT month, ROUND(sales) AS sales,
       ROUND(SUM(sales) OVER (ORDER BY month)) AS running_total
FROM monthly ORDER BY month;
