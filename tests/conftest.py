"""Shared test configuration and fixtures."""
import pytest
import pandas as pd
import numpy as np
from sqlalchemy import create_engine, text
from src.config import Config


@pytest.fixture(scope="session")
def db_engine():
    """Create a database engine for testing (requires running PostgreSQL)."""
    try:
        engine = create_engine(Config.get_database_url())
        # Test connection
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        yield engine
    except Exception as e:
        pytest.skip(f"Database not available: {e}")


@pytest.fixture
def sample_clean_data():
    """Create sample clean data for testing."""
    return pd.DataFrame({
        "InvoiceNo": ["536365", "536365", "536366", "536367"],
        "StockCode": ["85123A", "71053", "84406B", "84029G"],
        "Description": ["WHITE HANGING HEART", "WHITE METAL LANTERN", "CREAM CUPID HEART", "KNITTED UNION FLAG"],
        "Quantity": [6, 6, 8, 6],
        "InvoiceDate": pd.to_datetime([
            "2010-12-01 08:26:00", "2010-12-01 08:26:00", 
            "2010-12-01 10:00:00", "2010-12-02 08:26:00"
        ]),
        "UnitPrice": [2.55, 3.39, 2.75, 3.39],
        "CustomerID": [17850, 17850, 13047, 12583],
        "Country": ["United Kingdom"] * 4,
        "Revenue": [15.3, 20.34, 22.0, 20.34],
    })


@pytest.fixture
def sample_dimensions():
    """Create sample dimension tables for testing."""
    dim_date = pd.DataFrame({
        "date_id": [20101201, 20101202],
        "InvoiceDate": pd.to_datetime(["2010-12-01", "2010-12-02"]),
        "year": [2010, 2010],
        "month": [12, 12],
        "day": [1, 2],
        "quarter": [4, 4],
        "week_of_year": [48, 48],
        "day_of_week": [2, 3],  # Wed, Thu
        "month_name": ["December", "December"],
        "is_weekend": [False, False],
    })
    
    dim_product = pd.DataFrame({
        "product_id": [1, 2, 3, 4],
        "stock_code": ["85123A", "71053", "84406B", "84029G"],
        "description": ["WHITE HANGING HEART", "WHITE METAL LANTERN", "CREAM CUPID HEART", "KNITTED UNION FLAG"],
    })
    
    dim_customer = pd.DataFrame({
        "customer_id": [1, 2, 3],
        "customer_key": [17850, 13047, 12583],
        "country_id": [1, 1, 1],
    })
    
    dim_country = pd.DataFrame({
        "country_id": [1],
        "country_name": ["United Kingdom"],
    })
    
    return {
        "dim_date": dim_date,
        "dim_product": dim_product,
        "dim_customer": dim_customer,
        "dim_country": dim_country,
    }


# Pytest configuration
def pytest_configure(config):
    """Configure pytest."""
    config.addinivalue_line(
        "markers", "integration: mark test as integration test requiring database"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )