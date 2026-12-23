USE revenueiq;

-- 1. Total Revenue and Profit

SELECT
    SUM(amount) AS total_revenue,
    SUM(profit) AS total_profit
FROM order_details;


-- 2. Calculate Profit Margin

SELECT 
    ROUND(SUM(profit) / SUM(amount) * 100, 2)
    AS profit_margin
FROM order_details;

-- 3. Calculate Average Order Value

SELECT
    ROUND(SUM(amount) / COUNT(DISTINCT order_id), 2)
    AS average_order_value
FROM order_details;

-- 4. Monthly Revenue Analysis

SELECT
    DATE_FORMAT(o.order_date, '%Y-%m') AS month,
    SUM(d.amount) AS monthly_revenue
FROM orders o
JOIN order_details d
    ON o.order_id = d.order_id
GROUP BY month
ORDER BY month;

-- 5. Previous Month Revenue Analysis

SELECT
    DATE_FORMAT(o.order_date, '%Y-%m') AS month,
    SUM(d.amount) AS revenue,
    LAG(SUM(d.amount)) OVER (
        ORDER BY DATE_FORMAT(o.order_date, '%Y-%m')
    ) AS previous_revenue
FROM orders o
JOIN order_details d
    ON o.order_id = d.order_id
GROUP BY month
ORDER BY month;

---- 6. Month-over-Month Revenue Growth and Performance Analysis

WITH monthly_sales AS (
    SELECT
        DATE_FORMAT(o.order_date, '%Y-%m') AS month,
        SUM(d.amount) AS revenue,
        LAG(SUM(d.amount)) OVER (
            ORDER BY DATE_FORMAT(o.order_date, '%Y-%m')
        ) AS previous_revenue
    FROM orders o
    JOIN order_details d
        ON o.order_id = d.order_id
    GROUP BY month
)

SELECT
    month,
    revenue,
    previous_revenue,

    revenue - previous_revenue AS revenue_change,

    ROUND(
        (revenue - previous_revenue)
        / NULLIF(previous_revenue, 0) * 100, 2
    ) AS growth_percentage,

    CASE
        WHEN previous_revenue IS NULL THEN 'No Previous Data'
        WHEN previous_revenue = 0 THEN 'Undefined Growth'
        WHEN revenue >= previous_revenue * 1.20 THEN 'Strong Growth'
        WHEN revenue > previous_revenue THEN 'Moderate Growth'
        WHEN revenue = previous_revenue THEN 'Stable'
        WHEN revenue <= previous_revenue * 0.80 THEN 'Critical Decline'
        ELSE 'Moderate Decline'
    END AS performance_status

FROM monthly_sales
ORDER BY month;

-- 7. Root Cause Analysis: Order Volume vs Average Order Value

SELECT
    DATE_FORMAT(o.order_date, '%Y-%m') AS month,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(d.amount) AS total_revenue,
    ROUND(SUM(d.amount) / COUNT(DISTINCT o.order_id), 2)
        AS average_order_value
FROM orders o
JOIN order_details d
    ON o.order_id = d.order_id
WHERE o.order_date BETWEEN '2019-01-01' AND '2019-02-28'
GROUP BY month
ORDER BY month;

/*
Business Insight:

- Revenue declined by 37.46% in February 2019.
- Order volume decreased by 11.48%.
- Average order value decreased by 29.35%.
- Daily order volume remained relatively stable.
- Lower average order value was the primary
  contributor to the revenue decline.
*/

-- 8. Category-wise Revenue Analysis

SELECT
    d.category,
    DATE_FORMAT(o.order_date, '%Y-%m') AS month,
    SUM(d.amount) AS revenue,
    SUM(d.quantity) AS units_sold,
    SUM(d.profit) AS total_profit
FROM orders o
JOIN order_details d
    ON o.order_id = d.order_id
WHERE o.order_date BETWEEN '2019-01-01' AND '2019-02-28'
GROUP BY d.category, month
ORDER BY d.category, month;

/*
Business Insights:

- Electronics revenue declined by 52.86%.
- Electronics contributed 61.36% of total revenue decline.
- Electronics units sold decreased from 164 to 82.
- Electronics profit decreased by Rs. 2,858.
- Clothing profit increased despite declining revenue.
- Further investigation is required at subcategory level.
*/

-- 9. Electronics Subcategory Analysis

SELECT
    d.sub_category,
    DATE_FORMAT(o.order_date, '%Y-%m') AS month,
    SUM(d.amount) AS revenue,
    SUM(d.quantity) AS units_sold,
    SUM(d.profit) AS total_profit
FROM orders o
JOIN order_details d
    ON o.order_id = d.order_id
WHERE o.order_date BETWEEN '2019-01-01' AND '2019-02-28'
    AND d.category = 'Electronics'
GROUP BY d.sub_category, month
ORDER BY d.sub_category, month;

/*
Business Insights:

- Printer revenue declined by 81.27%.
- Electronic Games revenue declined by 74.64%.
- Together, these contributed Rs. 14,432 in lost revenue.
- Phone revenue increased despite a decline in profitability.
- Accessories recorded improved profitability despite lower sales.
*/

-- 10. Average Selling Price Analysis

SELECT
    d.sub_category,
    DATE_FORMAT(o.order_date, '%Y-%m') AS month,
    SUM(d.amount) AS revenue,
    SUM(d.quantity) AS units_sold,
    ROUND(SUM(d.amount) / SUM(d.quantity), 2)
        AS average_selling_price
FROM orders o
JOIN order_details d
    ON o.order_id = d.order_id
WHERE o.order_date BETWEEN '2019-01-01' AND '2019-02-28'
    AND d.category = 'Electronics'
GROUP BY d.sub_category, month
ORDER BY d.sub_category, month;

/*
Business Insights:

- Printer ASP decreased by approximately 26.80%.
- Electronic Games ASP decreased by approximately 25.32%.
- Reduced sales volume was the major contributor
  to revenue decline in both subcategories.
- Phone ASP increased significantly, but profitability declined.
- Further investigation into demand, inventory and
  product pricing is recommended.
*/

-- 11. Actual Sales vs Sales Targets

WITH actual_sales AS (
    SELECT
        DATE_FORMAT(o.order_date, '%Y-%m') AS month,
        d.category,
        SUM(d.amount) AS revenue
    FROM orders o
    JOIN order_details d
        ON o.order_id = d.order_id
    GROUP BY month, d.category
)

SELECT
    DATE_FORMAT(t.target_month, '%Y-%m') AS month,
    t.category,
    COALESCE(a.revenue, 0) AS actual_sales,
    t.target,
    COALESCE(a.revenue, 0) - t.target AS sales_variance
FROM sales_targets t
LEFT JOIN actual_sales a
    ON DATE_FORMAT(t.target_month, '%Y-%m') = a.month
    AND t.category = a.category
ORDER BY month, t.category;

-- 12. Target Achievement and Performance Classification

WITH actual_sales AS (
    SELECT
        DATE_FORMAT(o.order_date, '%Y-%m') AS month,
        d.category,
        SUM(d.amount) AS revenue
    FROM orders o
    JOIN order_details d
        ON o.order_id = d.order_id
    GROUP BY month, d.category
)

SELECT
    DATE_FORMAT(t.target_month, '%Y-%m') AS month,
    t.category,
    COALESCE(a.revenue, 0) AS actual_sales,
    t.target,

    COALESCE(a.revenue, 0) - t.target AS sales_variance,

    ROUND(
        COALESCE(a.revenue, 0) / NULLIF(t.target, 0) * 100, 2
    ) AS achievement_percentage,

    CASE
        WHEN t.target = 0 THEN 'Undefined'
        WHEN COALESCE(a.revenue, 0) > t.target THEN 'Exceeded'
        WHEN COALESCE(a.revenue, 0) = t.target THEN 'Achieved'
        ELSE 'Missed'
    END AS target_status

FROM sales_targets t
LEFT JOIN actual_sales a
    ON DATE_FORMAT(t.target_month, '%Y-%m') = a.month
    AND t.category = a.category

ORDER BY month, t.category;

/*
Business Insights:

- 16 out of 36 monthly category targets were exceeded.
- Electronics achieved the highest success rate of 75%.
- Clothing missed its target in 9 out of 12 months.
- All categories exceeded targets in November and March.
- All categories missed targets in July and September.
- Electronics targets increased by 77.78% in January.
*/

-- 13. State-wise Revenue Ranking

SELECT
    o.state,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(d.amount) AS revenue,
    SUM(d.profit) AS profit,

    RANK() OVER (
        ORDER BY SUM(d.amount) DESC
    ) AS revenue_rank,

    DENSE_RANK() OVER (
        ORDER BY SUM(d.amount) DESC
    ) AS dense_revenue_rank

FROM orders o
JOIN order_details d
    ON o.order_id = d.order_id
GROUP BY o.state
ORDER BY revenue DESC, o.state;

/*
Business Insights:

- Madhya Pradesh generated the highest revenue.
- Maharashtra generated the highest total profit.
- Madhya Pradesh and Maharashtra contributed
  46.46% of overall revenue.
- Four states recorded negative profits.
- Tamil Nadu recorded the highest loss of Rs. 2,216.
- Karnataka achieved a profit margin of 4.28%.
*/

-- 14. Loss-Making States Analysis

SELECT
    o.state,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(d.amount) AS revenue,
    SUM(d.profit) AS total_profit,
    ROUND(SUM(d.profit) / SUM(d.amount) * 100, 2)
        AS profit_margin
FROM orders o
JOIN order_details d
    ON o.order_id = d.order_id
GROUP BY o.state
HAVING SUM(d.profit) < 0
ORDER BY total_profit ASC;

/*
Business Insights:

- Four states recorded a combined loss of Rs. 3,642.
- Tamil Nadu contributed 60.85% of these losses.
- Punjab generated Rs. 16,786 in revenue
  but recorded a loss of Rs. 609.
- Category-level investigation is required.
*/

-- 15. Category-wise Regional Loss Analysis

SELECT
    o.state,
    d.category,
    SUM(d.amount) AS revenue,
    SUM(d.profit) AS total_profit
FROM orders o
JOIN order_details d
    ON o.order_id = d.order_id
WHERE o.state IN (
    SELECT o.state
    FROM orders o
    JOIN order_details d
        ON o.order_id = d.order_id
    GROUP BY o.state
    HAVING SUM(d.profit) < 0
)
GROUP BY o.state, d.category
ORDER BY o.state, total_profit;

/*
Business Insights:

- Furniture generated a combined loss of Rs. 3,492
  across the four loss-making states.

- Electronics generated a combined loss of Rs. 2,101.

- Clothing generated a combined profit of Rs. 1,951.

- Tamil Nadu Furniture recorded the largest
  individual category loss of Rs. 2,487.

- Punjab Electronics recorded a loss of Rs. 2,132.

- Further investigation into pricing, product costs
  and individual loss-making transactions is recommended.
*/