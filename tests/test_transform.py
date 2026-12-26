"""Tests for the transform module."""
import pytest
import pandas as pd
import numpy as np
from src.transform import (
    clean_data,
    REJECT_REASONS,
    prepare_dimension_tables,
    prepare_fact_table,
)


@pytest.fixture
def sample_raw_data():
    """Create sample raw data for testing."""
    return pd.DataFrame({
        "InvoiceNo": ["536365", "536366", "C536367", "536368", "536369", "536370"],
        "StockCode": ["85123A", "71053", "84406B", "84029G", "84029E", "22752"],
        "Description": ["WHITE HANGING HEART", "WHITE METAL LANTERN", "CREAM CUPID HEART", 
                        "KNITTED UNION FLAG", "RED WOOLLY HOTTIE", None],
        "Quantity": [6, 6, 8, 6, 2, 6],
        "InvoiceDate": pd.to_datetime([
            "2010-12-01 08:26:00", "2010-12-01 08:26:00", "2010-12-01 08:26:00",
            "2010-12-01 08:26:00", "2010-12-01 08:26:00", "2010-12-01 08:26:00"
        ]),
        "UnitPrice": [2.55, 3.39, 2.75, 3.39, 3.39, 0.0],
        "CustomerID": [17850.0, 17850.0, 17850.0, 17850.0, 17850.0, 13047.0],
        "Country": ["United Kingdom"] * 6,
    })


@pytest.fixture
def sample_raw_data_missing_customer():
    """Sample data with missing CustomerID."""
    return pd.DataFrame({
        "InvoiceNo": ["536365", "536366"],
        "StockCode": ["85123A", "71053"],
        "Description": ["WHITE HANGING HEART", "WHITE METAL LANTERN"],
        "Quantity": [6, 6],
        "InvoiceDate": pd.to_datetime(["2010-12-01 08:26:00", "2010-12-01 08:26:00"]),
        "UnitPrice": [2.55, 3.39],
        "CustomerID": [17850.0, np.nan],
        "Country": ["United Kingdom", "United Kingdom"],
    })


def test_clean_data_basic(sample_raw_data):
    """Test basic cleaning functionality."""
    clean_df, rejected_df = clean_data(sample_raw_data)
    
    # Should have 4 valid rows (excluding cancellation, missing description)
    # Note: row with UnitPrice=0 also has missing Description, so rejected for missing description first
    assert len(clean_df) == 4
    # Should have 2 rejected rows: 1 cancellation + 1 missing description (which also had 0 price)
    assert len(rejected_df) == 2


def test_clean_data_missing_customer_id(sample_raw_data_missing_customer):
    """Test rejection of rows with missing CustomerID."""
    clean_df, rejected_df = clean_data(sample_raw_data_missing_customer)
    
    assert len(clean_df) == 1
    assert len(rejected_df) == 1
    assert rejected_df.iloc[0]["reject_reason"] == REJECT_REASONS["MISSING_CUSTOMER_ID"]


def test_clean_data_cancellation_rejection(sample_raw_data):
    """Test that cancellations are rejected."""
    clean_df, rejected_df = clean_data(sample_raw_data)
    
    cancellation_rejected = rejected_df[rejected_df["reject_reason"] == REJECT_REASONS["CANCELLATION"]]
    assert len(cancellation_rejected) == 1
    assert cancellation_rejected.iloc[0]["InvoiceNo"] == "C536367"


def test_clean_data_non_positive_quantity():
    """Test rejection of non-positive quantity."""
    df = pd.DataFrame({
        "InvoiceNo": ["536365", "536366"],
        "StockCode": ["85123A", "71053"],
        "Description": ["PRODUCT A", "PRODUCT B"],
        "Quantity": [6, -2],
        "InvoiceDate": pd.to_datetime(["2010-12-01 08:26:00", "2010-12-01 08:26:00"]),
        "UnitPrice": [2.55, 3.39],
        "CustomerID": [17850.0, 17850.0],
        "Country": ["United Kingdom", "United Kingdom"],
    })
    
    clean_df, rejected_df = clean_data(df)
    
    assert len(clean_df) == 1
    assert len(rejected_df) == 1
    assert rejected_df.iloc[0]["reject_reason"] == REJECT_REASONS["NON_POSITIVE_QUANTITY"]


def test_clean_data_non_positive_price():
    """Test rejection of non-positive UnitPrice."""
    df = pd.DataFrame({
        "InvoiceNo": ["536365", "536366"],
        "StockCode": ["85123A", "71053"],
        "Description": ["PRODUCT A", "PRODUCT B"],
        "Quantity": [6, 6],
        "InvoiceDate": pd.to_datetime(["2010-12-01 08:26:00", "2010-12-01 08:26:00"]),
        "UnitPrice": [2.55, 0.0],
        "CustomerID": [17850.0, 17850.0],
        "Country": ["United Kingdom", "United Kingdom"],
    })
    
    clean_df, rejected_df = clean_data(df)
    
    assert len(clean_df) == 1
    assert len(rejected_df) == 1
    assert rejected_df.iloc[0]["reject_reason"] == REJECT_REASONS["NON_POSITIVE_PRICE"]


def test_clean_data_missing_description():
    """Test rejection of missing Description."""
    df = pd.DataFrame({
        "InvoiceNo": ["536365", "536366"],
        "StockCode": ["85123A", "71053"],
        "Description": ["PRODUCT A", None],
        "Quantity": [6, 6],
        "InvoiceDate": pd.to_datetime(["2010-12-01 08:26:00", "2010-12-01 08:26:00"]),
        "UnitPrice": [2.55, 3.39],
        "CustomerID": [17850.0, 17850.0],
        "Country": ["United Kingdom", "United Kingdom"],
    })
    
    clean_df, rejected_df = clean_data(df)
    
    assert len(clean_df) == 1
    assert len(rejected_df) == 1
    assert rejected_df.iloc[0]["reject_reason"] == REJECT_REASONS["MISSING_DESCRIPTION"]


def test_revenue_calculation(sample_raw_data):
    """Test that Revenue is calculated correctly."""
    clean_df, _ = clean_data(sample_raw_data)
    
    assert "Revenue" in clean_df.columns
    # Check first row: 6 * 2.55 = 15.3 (use approximate comparison for floating point)
    assert abs(clean_df.iloc[0]["Revenue"] - 15.3) < 0.001


def test_data_types_after_cleaning(sample_raw_data):
    """Test that data types are correct after cleaning."""
    clean_df, _ = clean_data(sample_raw_data)
    
    assert clean_df["CustomerID"].dtype == np.int64
    assert clean_df["Quantity"].dtype == np.int64
    assert clean_df["UnitPrice"].dtype == np.float64
    assert pd.api.types.is_datetime64_any_dtype(clean_df["InvoiceDate"])


def test_prepare_dimension_tables(sample_raw_data):
    """Test dimension table preparation."""
    clean_df, _ = clean_data(sample_raw_data)
    dims = prepare_dimension_tables(clean_df)
    
    assert "dim_date" in dims
    assert "dim_product" in dims
    assert "dim_customer" in dims
    assert "dim_country" in dims
    
    # Check dim_date has required columns
    assert "date_id" in dims["dim_date"].columns
    assert "year" in dims["dim_date"].columns
    assert "month" in dims["dim_date"].columns
    
    # Check dim_product has required columns
    assert "product_id" in dims["dim_product"].columns
    assert "stock_code" in dims["dim_product"].columns
    assert "description" in dims["dim_product"].columns
    
    # Check dim_customer has required columns
    assert "customer_id" in dims["dim_customer"].columns
    assert "customer_key" in dims["dim_customer"].columns  # Original CustomerID
    assert "country_id" in dims["dim_customer"].columns
    
    # Check dim_country has required columns
    assert "country_id" in dims["dim_country"].columns
    assert "country_name" in dims["dim_country"].columns


def test_prepare_fact_table(sample_raw_data):
    """Test fact table preparation."""
    clean_df, _ = clean_data(sample_raw_data)
    dims = prepare_dimension_tables(clean_df)
    fact = prepare_fact_table(clean_df, dims)
    
    # Check fact table has required columns (new schema with snake_case and line_number)
    expected_columns = [
        "sales_id", "date_id", "product_id", "customer_id", "country_id",
        "invoice_no", "line_number", "Quantity", "unit_price", "Revenue"
    ]
    for col in expected_columns:
        assert col in fact.columns
    
    # Check sales_id is sequential
    assert fact["sales_id"].tolist() == list(range(1, len(fact) + 1))
    
    # Check foreign keys are not null
    assert fact["date_id"].notna().all()
    assert fact["product_id"].notna().all()
    assert fact["customer_id"].notna().all()
    assert fact["country_id"].notna().all()
    
    # Check line_number is present and starts at 1 for each invoice
    assert fact["line_number"].notna().all()
    assert (fact["line_number"] >= 1).all()


def test_no_silent_drop(sample_raw_data):
    """Test that no rows are silently dropped - all input rows accounted for."""
    clean_df, rejected_df = clean_data(sample_raw_data)
    
    total_output = len(clean_df) + len(rejected_df)
    assert total_output == len(sample_raw_data)


def test_rejected_rows_have_reason_column(sample_raw_data):
    """Test that rejected rows have reject_reason column."""
    _, rejected_df = clean_data(sample_raw_data)
    
    assert "reject_reason" in rejected_df.columns
    assert rejected_df["reject_reason"].notna().all()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])