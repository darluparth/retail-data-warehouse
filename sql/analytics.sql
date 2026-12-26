-- Retail Data Warehouse Analytics Queries
-- ============================================
-- Each query is commented with its purpose.
-- Revenue = Quantity * UnitPrice on valid sales (cancellations excluded in ETL)
-- Cancellations are treated by excluding them entirely during the cleaning phase
-- (InvoiceNo starting with 'C' are rejected and not loaded into FactSales).

-- ============================================
-- 1. MONTHLY REVENUE
-- ============================================
-- Purpose: Show total revenue per month across all years
-- Uses: DimDate for date attributes, FactSales for revenue
SELECT 
    d.year,
    d.month,
    d.month_name,
    COUNT(DISTINCT f.invoice_no) AS order_count,
    SUM(f.revenue) AS monthly_revenue,
    SUM(f.quantity) AS total_quantity_sold
FROM FactSales f
JOIN DimDate d ON f.date_id = d.date_id
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month;

-- ============================================
-- 2. MONTH-OVER-MONTH GROWTH (Window Function)
-- ============================================
-- Purpose: Calculate month-over-month revenue growth rate
-- Uses: LAG window function to compare current month with previous month
WITH monthly_rev AS (
    SELECT 
        d.year,
        d.month,
        d.month_name,
        SUM(f.revenue) AS monthly_revenue
    FROM FactSales f
    JOIN DimDate d ON f.date_id = d.date_id
    GROUP BY d.year, d.month, d.month_name
)
SELECT 
    year,
    month,
    month_name,
    monthly_revenue,
    LAG(monthly_revenue) OVER (ORDER BY year, month) AS prev_month_revenue,
    CASE 
        WHEN LAG(monthly_revenue) OVER (ORDER BY year, month) = 0 THEN NULL
        WHEN LAG(monthly_revenue) OVER (ORDER BY year, month) IS NULL THEN NULL
        ELSE ROUND(
            (monthly_revenue - LAG(monthly_revenue) OVER (ORDER BY year, month)) 
            * 100.0 / LAG(monthly_revenue) OVER (ORDER BY year, month), 2
        )
    END AS mom_growth_pct
FROM monthly_rev
ORDER BY year, month;

-- ============================================
-- 3. TOP 10 PRODUCTS BY REVENUE
-- ============================================
-- Purpose: Identify the highest revenue-generating products
-- Uses: DimProduct for product details, FactSales for revenue aggregation
SELECT 
    p.product_id,
    p.stock_code,
    p.description,
    SUM(f.revenue) AS total_revenue,
    SUM(f.quantity) AS total_quantity_sold,
    COUNT(DISTINCT f.invoice_no) AS order_count,
    ROUND(AVG(f.unit_price), 2) AS avg_unit_price
FROM FactSales f
JOIN DimProduct p ON f.product_id = p.product_id
GROUP BY p.product_id, p.stock_code, p.description
ORDER BY total_revenue DESC
LIMIT 10;

-- ============================================
-- 4. TOP PRODUCTS PER COUNTRY (RANK)
-- ============================================
-- Purpose: Find the top-selling product in each country by revenue
-- Uses: RANK window function partitioned by country
WITH product_country_rev AS (
    SELECT 
        c.country_name,
        p.product_id,
        p.stock_code,
        p.description,
        SUM(f.revenue) AS total_revenue,
        SUM(f.quantity) AS total_quantity
    FROM FactSales f
    JOIN DimProduct p ON f.product_id = p.product_id
    JOIN DimCountry c ON f.country_id = c.country_id
    GROUP BY c.country_name, p.product_id, p.stock_code, p.description
),
ranked AS (
    SELECT 
        *,
        RANK() OVER (PARTITION BY country_name ORDER BY total_revenue DESC) AS revenue_rank
    FROM product_country_rev
)
SELECT 
    country_name,
    stock_code,
    description,
    total_revenue,
    total_quantity,
    revenue_rank
FROM ranked
WHERE revenue_rank <= 3  -- Top 3 per country
ORDER BY country_name, revenue_rank;

-- ============================================
-- 5. COUNTRY PERFORMANCE
-- ============================================
-- Purpose: Analyze sales performance by country
-- Uses: DimCountry for country names, FactSales for metrics
SELECT 
    c.country_name,
    COUNT(DISTINCT f.invoice_no) AS total_orders,
    COUNT(DISTINCT f.customer_id) AS unique_customers,
    SUM(f.quantity) AS total_quantity,
    SUM(f.revenue) AS total_revenue,
    ROUND(AVG(f.revenue), 2) AS avg_order_value,
    ROUND(SUM(f.revenue) / COUNT(DISTINCT f.customer_id), 2) AS revenue_per_customer
FROM FactSales f
JOIN DimCountry c ON f.country_id = c.country_id
GROUP BY c.country_name
ORDER BY total_revenue DESC;

-- ============================================
-- 6. ORDER COUNTS
-- ============================================
-- Purpose: Count of orders (unique invoices) by various dimensions
-- Uses: FactSales invoice_no for order identification
SELECT 
    d.year,
    d.month,
    d.month_name,
    COUNT(DISTINCT f.invoice_no) AS order_count,
    COUNT(*) AS line_items,
    ROUND(COUNT(*)::numeric / COUNT(DISTINCT f.invoice_no), 2) AS avg_line_items_per_order
FROM FactSales f
JOIN DimDate d ON f.date_id = d.date_id
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month;

-- ============================================
-- 7. AVERAGE ORDER VALUE (AOV)
-- ============================================
-- Purpose: Calculate average order value overall and by month
-- Uses: Revenue per invoice divided by count of invoices
SELECT 
    d.year,
    d.month,
    d.month_name,
    COUNT(DISTINCT f.invoice_no) AS order_count,
    SUM(f.revenue) AS total_revenue,
    ROUND(SUM(f.revenue) / COUNT(DISTINCT f.invoice_no), 2) AS avg_order_value
FROM FactSales f
JOIN DimDate d ON f.date_id = d.date_id
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month;

-- Overall AOV
SELECT 
    'Overall' AS period,
    COUNT(DISTINCT invoice_no) AS total_orders,
    SUM(revenue) AS total_revenue,
    ROUND(SUM(revenue) / COUNT(DISTINCT invoice_no), 2) AS avg_order_value
FROM FactSales;

-- ============================================
-- 8. REPEAT VS ONE-TIME CUSTOMERS
-- ============================================
-- Purpose: Segment customers by purchase frequency
-- Uses: Count of distinct invoices per customer
WITH customer_orders AS (
    SELECT 
        c.customer_key,
        c.customer_id,
        COUNT(DISTINCT f.invoice_no) AS order_count,
        SUM(f.revenue) AS total_revenue
    FROM FactSales f
    JOIN DimCustomer c ON f.customer_id = c.customer_id
    GROUP BY c.customer_key, c.customer_id
),
customer_segments AS (
    SELECT 
        CASE 
            WHEN order_count = 1 THEN 'One-Time'
            ELSE 'Repeat'
        END AS customer_type,
        COUNT(*) AS customer_count,
        SUM(total_revenue) AS segment_revenue,
        ROUND(AVG(total_revenue), 2) AS avg_revenue_per_customer,
        ROUND(AVG(order_count), 2) AS avg_orders_per_customer
    FROM customer_orders
    GROUP BY 
        CASE 
            WHEN order_count = 1 THEN 'One-Time'
            ELSE 'Repeat'
        END
)
SELECT * FROM customer_segments
ORDER BY customer_type;

-- ============================================
-- 9. COHORT RETENTION (CTE)
-- ============================================
-- Purpose: Track customer retention by cohort (first purchase month)
-- Uses: CTEs to calculate first purchase date per customer, then track subsequent months
WITH customer_first_order AS (
    SELECT 
        c.customer_key,
        c.customer_id,
        MIN(d.full_date) AS first_order_date,
        DATE_TRUNC('month', MIN(d.full_date))::date AS cohort_month
    FROM FactSales f
    JOIN DimCustomer c ON f.customer_id = c.customer_id
    JOIN DimDate d ON f.date_id = d.date_id
    GROUP BY c.customer_key, c.customer_id
),
customer_monthly_activity AS (
    SELECT 
        cfo.customer_key,
        cfo.cohort_month,
        DATE_TRUNC('month', d.full_date)::date AS activity_month,
        EXTRACT(MONTH FROM AGE(DATE_TRUNC('month', d.full_date), cfo.cohort_month))::int AS month_number
    FROM customer_first_order cfo
    JOIN FactSales f ON f.customer_id = cfo.customer_id
    JOIN DimDate d ON f.date_id = d.date_id
    GROUP BY cfo.customer_key, cfo.cohort_month, DATE_TRUNC('month', d.full_date)
),
cohort_retention AS (
    SELECT 
        cohort_month,
        month_number,
        COUNT(DISTINCT customer_key) AS active_customers
    FROM customer_monthly_activity
    GROUP BY cohort_month, month_number
),
cohort_sizes AS (
    SELECT 
        cohort_month,
        COUNT(DISTINCT customer_key) AS cohort_size
    FROM customer_first_order
    GROUP BY cohort_month
)
SELECT 
    cr.cohort_month,
    cs.cohort_size,
    cr.month_number,
    cr.active_customers,
    ROUND(cr.active_customers * 100.0 / cs.cohort_size, 2) AS retention_pct
FROM cohort_retention cr
JOIN cohort_sizes cs ON cr.cohort_month = cs.cohort_month
WHERE cr.month_number <= 12  -- First 12 months
ORDER BY cr.cohort_month, cr.month_number;

-- ============================================
-- 10. CUSTOMER LIFETIME VALUE (CLV)
-- ============================================
-- Purpose: Estimate customer lifetime value
-- Uses: Total revenue per customer, average order value, purchase frequency, estimated lifespan
WITH customer_metrics AS (
    SELECT 
        c.customer_key,
        c.customer_id,
        COUNT(DISTINCT f.invoice_no) AS total_orders,
        SUM(f.revenue) AS total_revenue,
        MIN(d.full_date) AS first_order_date,
        MAX(d.full_date) AS last_order_date,
        ROUND(SUM(f.revenue) / COUNT(DISTINCT f.invoice_no), 2) AS avg_order_value,
        ROUND(COUNT(DISTINCT f.invoice_no) / 
              GREATEST(EXTRACT(DAY FROM (MAX(d.full_date) - MIN(d.full_date))) / 30.0, 1), 2) AS orders_per_month
    FROM FactSales f
    JOIN DimCustomer c ON f.customer_id = c.customer_id
    JOIN DimDate d ON f.date_id = d.date_id
    GROUP BY c.customer_key, c.customer_id
),
clv_calculation AS (
    SELECT 
        customer_key,
        customer_id,
        total_orders,
        total_revenue,
        avg_order_value,
        orders_per_month,
        -- Estimate lifespan in months (based on cohort or overall average)
        -- Simplified: use average customer lifespan from data
        CASE 
            WHEN orders_per_month > 0 THEN ROUND(avg_order_value * orders_per_month * 12, 2)  -- Annual value
            ELSE total_revenue
        END AS estimated_annual_value,
        -- Simple CLV: annual value * estimated years (e.g., 2 years for retail)
        CASE 
            WHEN orders_per_month > 0 THEN ROUND(avg_order_value * orders_per_month * 12 * 2, 2)
            ELSE total_revenue
        END AS estimated_clv_2yr
    FROM customer_metrics
)
SELECT 
    customer_key,
    customer_id,
    total_orders,
    total_revenue,
    avg_order_value,
    orders_per_month,
    estimated_annual_value,
    estimated_clv_2yr
FROM clv_calculation
ORDER BY estimated_clv_2yr DESC
LIMIT 20;

-- ============================================
-- 11. PRODUCT CATEGORY ANALYSIS (if categories existed)
-- ============================================
-- Note: Source data doesn't have explicit categories.
-- We can infer from StockCode patterns or Description keywords.

-- ============================================
-- 12. SALES BY DAY OF WEEK
-- ============================================
SELECT 
    d.day_of_week,
    CASE d.day_of_week
        WHEN 0 THEN 'Monday'
        WHEN 1 THEN 'Tuesday'
        WHEN 2 THEN 'Wednesday'
        WHEN 3 THEN 'Thursday'
        WHEN 4 THEN 'Friday'
        WHEN 5 THEN 'Saturday'
        WHEN 6 THEN 'Sunday'
    END AS day_name,
    COUNT(DISTINCT f.invoice_no) AS order_count,
    SUM(f.revenue) AS total_revenue,
    ROUND(AVG(f.revenue), 2) AS avg_order_value
FROM FactSales f
JOIN DimDate d ON f.date_id = d.date_id
GROUP BY d.day_of_week
ORDER BY d.day_of_week;

-- ============================================
-- RFM ANALYTICS QUERIES
-- ============================================

-- ============================================
-- 13. RFM SEGMENT DISTRIBUTION
-- ============================================
-- Purpose: Show count and percentage of customers in each RFM segment
-- Uses: FactRFM for scores, DimRFMSegment for segment names
SELECT 
    s.segment_name,
    s.segment_description,
    COUNT(r.customer_id) AS customer_count,
    ROUND(COUNT(r.customer_id) * 100.0 / SUM(COUNT(r.customer_id)) OVER (), 2) AS pct_of_customers,
    ROUND(AVG(r.recency_days), 1) AS avg_recency_days,
    ROUND(AVG(r.frequency), 1) AS avg_frequency,
    ROUND(AVG(r.monetary), 2) AS avg_monetary
FROM FactRFM r
JOIN DimRFMSegment s ON r.segment_id = s.segment_id
GROUP BY s.segment_id, s.segment_name, s.segment_description
ORDER BY customer_count DESC;

-- ============================================
-- 14. RFM SEGMENT REVENUE CONTRIBUTION
-- ============================================
-- Purpose: Show revenue contribution by RFM segment
-- Uses: FactRFM for monetary, DimRFMSegment for segment names
SELECT 
    s.segment_name,
    COUNT(r.customer_id) AS customer_count,
    ROUND(SUM(r.monetary), 2) AS segment_revenue,
    ROUND(SUM(r.monetary) * 100.0 / SUM(SUM(r.monetary)) OVER (), 2) AS pct_of_total_revenue,
    ROUND(AVG(r.monetary), 2) AS avg_customer_value
FROM FactRFM r
JOIN DimRFMSegment s ON r.segment_id = s.segment_id
GROUP BY s.segment_id, s.segment_name
ORDER BY segment_revenue DESC;

-- ============================================
-- 15. TOP CUSTOMERS BY RFM SCORE
-- ============================================
-- Purpose: Identify highest-value customers by RFM score
-- Uses: FactRFM for scores, DimCustomer for customer details
SELECT 
    c.customer_key,
    c.customer_id,
    r.rfm_score,
    s.segment_name,
    r.recency_days,
    r.frequency,
    r.monetary,
    r.recency_score,
    r.frequency_score,
    r.monetary_score
FROM FactRFM r
JOIN DimCustomer c ON r.customer_id = c.customer_id
JOIN DimRFMSegment s ON r.segment_id = s.segment_id
WHERE r.rfm_score IN ('555', '554', '545', '455')  -- Top RFM scores
ORDER BY r.monetary DESC
LIMIT 20;

-- ============================================
-- 16. CUSTOMERS AT RISK (Low Recency, High Value)
-- ============================================
-- Purpose: Identify valuable customers who haven't purchased recently
-- Uses: FactRFM for recency and monetary scores
SELECT 
    c.customer_key,
    c.customer_id,
    r.recency_days,
    r.frequency,
    r.monetary,
    r.rfm_score,
    s.segment_name
FROM FactRFM r
JOIN DimCustomer c ON r.customer_id = c.customer_id
JOIN DimRFMSegment s ON r.segment_id = s.segment_id
WHERE r.recency_score <= 2 
  AND r.monetary_score >= 4
ORDER BY r.monetary DESC;

-- ============================================
-- 17. NEW CUSTOMERS (High Recency, Low Frequency)
-- ============================================
-- Purpose: Identify recent first-time buyers with potential
-- Uses: FactRFM for recency and frequency scores
SELECT 
    c.customer_key,
    c.customer_id,
    r.recency_days,
    r.frequency,
    r.monetary,
    r.rfm_score,
    s.segment_name
FROM FactRFM r
JOIN DimCustomer c ON r.customer_id = c.customer_id
JOIN DimRFMSegment s ON r.segment_id = s.segment_id
WHERE r.recency_score >= 4 
  AND r.frequency_score <= 2
ORDER BY r.monetary DESC;

-- ============================================
-- 18. RFM SCORE DISTRIBUTION HEATMAP DATA
-- ============================================
-- Purpose: Data for RFM score heatmap visualization (Recency vs Frequency vs Monetary)
-- Uses: FactRFM for all three scores
SELECT 
    recency_score,
    frequency_score,
    monetary_score,
    COUNT(*) AS customer_count,
    ROUND(AVG(monetary), 2) AS avg_monetary
FROM FactRFM
GROUP BY recency_score, frequency_score, monetary_score
ORDER BY recency_score DESC, frequency_score DESC, monetary_score DESC;

-- ============================================
-- 19. COUNTRY RFM BREAKDOWN
-- ============================================
-- Purpose: RFM segment distribution by country
-- Uses: FactRFM, DimCustomer, DimCountry, DimRFMSegment
SELECT 
    co.country_name,
    s.segment_name,
    COUNT(r.customer_id) AS customer_count,
    ROUND(AVG(r.monetary), 2) AS avg_monetary
FROM FactRFM r
JOIN DimCustomer c ON r.customer_id = c.customer_id
JOIN DimCountry co ON c.country_id = co.country_id
JOIN DimRFMSegment s ON r.segment_id = s.segment_id
GROUP BY co.country_name, s.segment_name
ORDER BY co.country_name, customer_count DESC;

-- ============================================
-- 20. RFM TREND OVER TIME (Cohort-based)
-- ============================================
-- Purpose: Track how RFM segments change for customer cohorts over time
-- Uses: FactSales for historical data, FactRFM for current segments
WITH customer_cohort AS (
    SELECT 
        c.customer_key,
        c.customer_id,
        DATE_TRUNC('month', MIN(d.full_date))::date AS cohort_month
    FROM FactSales f
    JOIN DimCustomer c ON f.customer_id = c.customer_id
    JOIN DimDate d ON f.date_id = d.date_id
    GROUP BY c.customer_key, c.customer_id
),
cohort_rfm AS (
    SELECT 
        cc.cohort_month,
        s.segment_name,
        COUNT(r.customer_id) AS customer_count,
        ROUND(AVG(r.monetary), 2) AS avg_monetary
    FROM customer_cohort cc
    JOIN FactRFM r ON r.customer_id = cc.customer_id
    JOIN DimRFMSegment s ON r.segment_id = s.segment_id
    GROUP BY cc.cohort_month, s.segment_name
)
SELECT 
    cohort_month,
    segment_name,
    customer_count,
    avg_monetary
FROM cohort_rfm
ORDER BY cohort_month, customer_count DESC;