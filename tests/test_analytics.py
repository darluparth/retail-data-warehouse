"""Tests for the SQL analytics queries."""
import pytest
from sqlalchemy import create_engine, text
from tests.conftest import sample_dimensions, sample_clean_data


@pytest.fixture(scope="function")
def populated_db(db_engine):
    """Create schema and populate with test data."""
    from src.load import create_schema, load_dimensions, load_fact_table
    from src.transform import prepare_fact_table
    
    create_schema(db_engine)
    load_dimensions(db_engine, sample_dimensions)
    fact_df = prepare_fact_table(sample_clean_data, sample_dimensions)
    load_fact_table(db_engine, fact_df)
    
    yield db_engine
    
    # Cleanup
    with db_engine.begin() as conn:
        conn.execute(text("TRUNCATE FactSales, DimCustomer, DimProduct, DimDate, DimCountry CASCADE"))


def test_monthly_revenue_query(populated_db):
    """Test monthly revenue query returns expected results."""
    query = """
    SELECT 
        d.year,
        d.month,
        SUM(f.revenue) AS monthly_revenue
    FROM FactSales f
    JOIN DimDate d ON f.date_id = d.date_id
    GROUP BY d.year, d.month
    ORDER BY d.year, d.month
    """
    
    with populated_db.connect() as conn:
        result = conn.execute(text(query)).fetchall()
    
    assert len(result) == 2  # Two months in test data
    # Check December 2010
    dec_row = [r for r in result if r.year == 2010 and r.month == 12][0]
    assert dec_row.monthly_revenue == 57.64  # 15.3 + 20.34 + 22.0
    # Check second month (if any data in sample_clean_data spans two months)


def test_top_products_query(populated_db):
    """Test top products query."""
    query = """
    SELECT 
        p.stock_code,
        p.description,
        SUM(f.revenue) AS total_revenue
    FROM FactSales f
    JOIN DimProduct p ON f.product_id = p.product_id
    GROUP BY p.stock_code, p.description
    ORDER BY total_revenue DESC
    LIMIT 10
    """
    
    with populated_db.connect() as conn:
        result = conn.execute(text(query)).fetchall()
    
    assert len(result) > 0
    # Top product should be 85123A (WHITE HANGING HEART) with revenue 15.3
    top = result[0]
    assert top.stock_code == "85123A"
    assert top.total_revenue == 15.3


def test_country_performance_query(populated_db):
    """Test country performance query."""
    query = """
    SELECT 
        c.country_name,
        COUNT(DISTINCT f.invoice_no) AS total_orders,
        SUM(f.revenue) AS total_revenue
    FROM FactSales f
    JOIN DimCountry c ON f.country_id = c.country_id
    GROUP BY c.country_name
    ORDER BY total_revenue DESC
    """
    
    with populated_db.connect() as conn:
        result = conn.execute(text(query)).fetchall()
    
    assert len(result) == 1
    assert result[0].country_name == "United Kingdom"
    assert result[0].total_orders == 3  # 3 unique invoices in test data
    assert result[0].total_revenue == 57.64


def test_repeat_vs_onetime_customers_query(populated_db):
    """Test repeat vs one-time customers query."""
    query = """
    WITH customer_orders AS (
        SELECT 
            c.customer_key,
            COUNT(DISTINCT f.invoice_no) AS order_count
        FROM FactSales f
        JOIN DimCustomer c ON f.customer_id = c.customer_id
        GROUP BY c.customer_key
    )
    SELECT 
        CASE WHEN order_count = 1 THEN 'One-Time' ELSE 'Repeat' END AS customer_type,
        COUNT(*) AS customer_count
    FROM customer_orders
    GROUP BY CASE WHEN order_count = 1 THEN 'One-Time' ELSE 'Repeat' END
    """
    
    with populated_db.connect() as conn:
        result = conn.execute(text(query)).fetchall()
    
    # Customer 17850 has 2 orders, 13047 and 12583 have 1 each
    # So: 1 Repeat, 2 One-Time
    customer_types = {r.customer_type: r.customer_count for r in result}
    assert customer_types.get("Repeat", 0) == 1
    assert customer_types.get("One-Time", 0) == 2


def test_avg_order_value_query(populated_db):
    """Test average order value query."""
    query = """
    SELECT 
        COUNT(DISTINCT invoice_no) AS order_count,
        SUM(revenue) AS total_revenue,
        ROUND(SUM(revenue) / COUNT(DISTINCT invoice_no), 2) AS avg_order_value
    FROM FactSales
    """
    
    with populated_db.connect() as conn:
        result = conn.execute(text(query)).fetchone()
    
    assert result.order_count == 3
    assert result.total_revenue == 57.64
    assert result.avg_order_value == 19.21  # 57.64 / 3


def test_cohort_retention_query(populated_db):
    """Test cohort retention query returns results."""
    query = """
    WITH customer_first_order AS (
        SELECT 
            c.customer_key,
            DATE_TRUNC('month', MIN(d.full_date))::date AS cohort_month
        FROM FactSales f
        JOIN DimCustomer c ON f.customer_id = c.customer_id
        JOIN DimDate d ON f.date_id = d.date_id
        GROUP BY c.customer_key
    ),
    customer_monthly_activity AS (
        SELECT 
            cfo.customer_key,
            cfo.cohort_month,
            DATE_TRUNC('month', d.full_date)::date AS activity_month,
            EXTRACT(MONTH FROM AGE(DATE_TRUNC('month', d.full_date), cfo.cohort_month))::int AS month_number
        FROM customer_first_order cfo
        JOIN FactSales f ON f.customer_id = cfo.customer_key
        JOIN DimDate d ON f.date_id = d.date_id
        GROUP BY cfo.customer_key, cfo.cohort_month, DATE_TRUNC('month', d.full_date)
    )
    SELECT * FROM customer_monthly_activity
    """
    
    with populated_db.connect() as conn:
        result = conn.execute(text(query)).fetchall()
    
    # Should have activity records for all customers
    assert len(result) > 0


def test_customer_lifetime_value_query(populated_db):
    """Test customer lifetime value query."""
    query = """
    WITH customer_metrics AS (
        SELECT 
            c.customer_key,
            COUNT(DISTINCT f.invoice_no) AS total_orders,
            SUM(f.revenue) AS total_revenue,
            ROUND(SUM(f.revenue) / COUNT(DISTINCT f.invoice_no), 2) AS avg_order_value
        FROM FactSales f
        JOIN DimCustomer c ON f.customer_id = c.customer_id
        GROUP BY c.customer_key
    )
    SELECT 
        customer_key,
        total_orders,
        total_revenue,
        avg_order_value
    FROM customer_metrics
    ORDER BY total_revenue DESC
    """
    
    with populated_db.connect() as conn:
        result = conn.execute(text(query)).fetchall()
    
    assert len(result) == 3  # 3 customers in test data
    # Top customer by revenue should be 17850
    assert result[0].customer_key == 17850
    assert result[0].total_revenue == 35.64  # 15.3 + 20.34


def test_sales_by_day_of_week_query(populated_db):
    """Test sales by day of week query."""
    query = """
    SELECT 
        d.day_of_week,
        COUNT(DISTINCT f.invoice_no) AS order_count,
        SUM(f.revenue) AS total_revenue
    FROM FactSales f
    JOIN DimDate d ON f.date_id = d.date_id
    GROUP BY d.day_of_week
    ORDER BY d.day_of_week
    """
    
    with populated_db.connect() as conn:
        result = conn.execute(text(query)).fetchall()
    
    # Test data has dates on Wed (2) and Thu (3)
    day_counts = {r.day_of_week: r.order_count for r in result}
    assert 2 in day_counts  # Wednesday
    assert 3 in day_counts  # Thursday


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-m", "integration"])