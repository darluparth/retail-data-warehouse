"""Tests for the extract module."""
import pytest
import pandas as pd
from src.extract import extract_raw_data, get_data_info


def test_extract_raw_data():
    """Test that raw data extraction works."""
    df = extract_raw_data()
    
    assert isinstance(df, pd.DataFrame)
    assert len(df) > 0
    assert len(df.columns) == 8
    
    expected_columns = [
        "InvoiceNo", "StockCode", "Description", "Quantity",
        "InvoiceDate", "UnitPrice", "CustomerID", "Country"
    ]
    for col in expected_columns:
        assert col in df.columns


def test_get_data_info():
    """Test data info function."""
    df = extract_raw_data()
    info = get_data_info(df)
    
    assert "shape" in info
    assert "columns" in info
    assert "dtypes" in info
    assert "missing_values" in info
    assert "memory_usage_mb" in info
    
    assert info["shape"][0] > 0
    assert info["shape"][1] == 8
    assert isinstance(info["missing_values"], dict)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])