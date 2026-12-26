"""Tests for the load module."""
import pytest
import pandas as pd
from src.load import (
    get_engine,
    create_schema,
    table_exists,
    get_row_count,
    upsert_dimension,
    upsert_fact_table,
    load_dimensions,
    load_fact_table,
    validate_load,
)
from tests.conftest import sample_dimensions, sample_clean_data


@pytest.mark.integration
def test_get_engine(db_engine):
    """Test that engine creation works."""
    assert db_engine is not None


@pytest.mark.integration
def test_create_schema(db_engine, sample_dimensions):
    """Test schema creation."""
    create_schema(db_engine)
    
    # Check all tables exist
    assert table_exists(db_engine, "DimDate")
    assert table_exists(db_engine, "DimProduct")
    assert table_exists(db_engine, "DimCustomer")
    assert table_exists(db_engine, "DimCountry")
    assert table_exists(db_engine, "FactSales")


@pytest.mark.integration
def test_load_dimensions(db_engine, sample_dimensions):
    """Test loading dimension tables."""
    create_schema(db_engine)
    
    counts = load_dimensions(db_engine, sample_dimensions)
    
    assert counts["DimDate"] == 2
    assert counts["DimProduct"] == 4
    assert counts["DimCustomer"] == 3
    assert counts["DimCountry"] == 1
    
    # Verify row counts in database
    assert get_row_count(db_engine, "DimDate") == 2
    assert get_row_count(db_engine, "DimProduct") == 4
    assert get_row_count(db_engine, "DimCustomer") == 3
    assert get_row_count(db_engine, "DimCountry") == 1


@pytest.mark.integration
def test_load_fact_table(db_engine, sample_dimensions, sample_clean_data):
    """Test loading fact table."""
    create_schema(db_engine)
    load_dimensions(db_engine, sample_dimensions)
    
    # Prepare fact table
    from src.transform import prepare_fact_table
    fact_df = prepare_fact_table(sample_clean_data, sample_dimensions)
    
    count = load_fact_table(db_engine, fact_df)
    
    assert count == len(fact_df)
    assert get_row_count(db_engine, "FactSales") == len(fact_df)


@pytest.mark.integration
def test_validate_load(db_engine, sample_dimensions, sample_clean_data):
    """Test load validation."""
    create_schema(db_engine)
    load_dimensions(db_engine, sample_dimensions)
    
    from src.transform import prepare_fact_table
    fact_df = prepare_fact_table(sample_clean_data, sample_dimensions)
    load_fact_table(db_engine, fact_df)
    
    expected_counts = {
        "DimDate": 2,
        "DimProduct": 4,
        "DimCustomer": 3,
        "DimCountry": 1,
        "FactSales": len(fact_df),
    }
    
    assert validate_load(db_engine, expected_counts) is True


@pytest.mark.integration
def test_rerun_idempotency(db_engine, sample_dimensions, sample_clean_data):
    """Test that running load twice doesn't create duplicates."""
    create_schema(db_engine)
    
    # First load
    load_dimensions(db_engine, sample_dimensions)
    from src.transform import prepare_fact_table
    fact_df = prepare_fact_table(sample_clean_data, sample_dimensions)
    load_fact_table(db_engine, fact_df)
    
    counts_after_first = {
        "DimDate": get_row_count(db_engine, "DimDate"),
        "DimProduct": get_row_count(db_engine, "DimProduct"),
        "DimCustomer": get_row_count(db_engine, "DimCustomer"),
        "DimCountry": get_row_count(db_engine, "DimCountry"),
        "FactSales": get_row_count(db_engine, "FactSales"),
    }
    
    # Second load (same data)
    load_dimensions(db_engine, sample_dimensions)
    load_fact_table(db_engine, fact_df)
    
    counts_after_second = {
        "DimDate": get_row_count(db_engine, "DimDate"),
        "DimProduct": get_row_count(db_engine, "DimProduct"),
        "DimCustomer": get_row_count(db_engine, "DimCustomer"),
        "DimCountry": get_row_count(db_engine, "DimCountry"),
        "FactSales": get_row_count(db_engine, "FactSales"),
    }
    
    # Counts should be identical
    assert counts_after_first == counts_after_second


@pytest.mark.integration
def test_foreign_key_constraints(db_engine, sample_dimensions, sample_clean_data):
    """Test that foreign key constraints are enforced."""
    create_schema(db_engine)
    load_dimensions(db_engine, sample_dimensions)
    
    from src.transform import prepare_fact_table
    fact_df = prepare_fact_table(sample_clean_data, sample_dimensions)
    load_fact_table(db_engine, fact_df)
    
    # Try to insert fact with invalid foreign key - should fail
    from sqlalchemy import text
    invalid_fact = pd.DataFrame({
        "sales_id": [999],
        "date_id": [99999999],  # Non-existent date_id
        "product_id": [1],
        "customer_id": [1],
        "country_id": [1],
        "InvoiceNo": ["TEST001"],
        "Quantity": [1],
        "UnitPrice": [10.0],
        "Revenue": [10.0],
    })
    
    with pytest.raises(Exception):
        with db_engine.begin() as conn:
            conn.execute(text("""
                INSERT INTO FactSales (sales_id, date_id, product_id, customer_id, country_id, 
                                     invoice_no, quantity, unit_price, revenue)
                VALUES (999, 99999999, 1, 1, 1, 'TEST001', 1, 10.0, 10.0)
            """))


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-m", "integration"])