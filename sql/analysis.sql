.headers on
.mode column

-- 1. Total orders and revenue
SELECT COUNT(DISTINCT InvoiceNo) AS orders,
       ROUND(SUM(Revenue), 2) AS total_revenue
FROM fact_sales;

-- 2. Revenue by month
SELECT InvoiceMonth, ROUND(SUM(Revenue), 2) AS revenue
FROM fact_sales
GROUP BY InvoiceMonth
ORDER BY InvoiceMonth;

-- 3. Top 10 customers by revenue (JOIN to dimension table)
SELECT c.CustomerID, c.Country, ROUND(SUM(f.Revenue), 2) AS revenue
FROM fact_sales f
JOIN dim_customer c ON f.CustomerID = c.CustomerID
GROUP BY c.CustomerID, c.Country
ORDER BY revenue DESC
LIMIT 10;

-- 4. Top 10 products ranked by revenue (window function)
SELECT p.Description,
       ROUND(SUM(f.Revenue), 2) AS revenue,
       RANK() OVER (ORDER BY SUM(f.Revenue) DESC) AS revenue_rank
FROM fact_sales f
JOIN dim_product p ON f.StockCode = p.StockCode
GROUP BY p.StockCode, p.Description
ORDER BY revenue_rank
LIMIT 10;

-- 5. Month-over-month growth (LAG window function)
WITH monthly AS (
    SELECT InvoiceMonth, SUM(Revenue) AS revenue
    FROM fact_sales
    GROUP BY InvoiceMonth
)
SELECT InvoiceMonth,
       ROUND(revenue, 2) AS revenue,
       ROUND((revenue - LAG(revenue) OVER (ORDER BY InvoiceMonth))
             * 100.0 / LAG(revenue) OVER (ORDER BY InvoiceMonth), 1) AS growth_pct
FROM monthly
ORDER BY InvoiceMonth;