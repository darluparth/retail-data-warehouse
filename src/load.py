"""Data loading module for the Retail Data Warehouse project."""
import pandas as pd
from sqlalchemy import create_engine, text, inspect
from src.config import Config


def get_engine():
    """Create and return SQLAlchemy engine."""
    database_url = Config.get_database_url()
    engine = create_engine(database_url, echo=False)
    return engine


def create_schema(engine) -> None:
    """Create the database schema from schema.sql."""
    schema_path = Config.BASE_DIR / "sql" / "schema.sql"
    
    if not schema_path.exists():
        raise FileNotFoundError(f"Schema file not found at {schema_path}")
    
    with open(schema_path, "r") as f:
        schema_sql = f.read()
    
    with engine.connect() as conn:
        # Split by semicolon and execute each statement
        statements = [s.strip() for s in schema_sql.split(";") if s.strip()]
        for stmt in statements:
            if stmt:
                conn.execute(text(stmt))
        conn.commit()
    
    print("Schema created successfully.")


def table_exists(engine, table_name: str) -> bool:
    """Check if a table exists in the database."""
    inspector = inspect(engine)
    return table_name in inspector.get_table_names()


def get_row_count(engine, table_name: str) -> int:
    """Get row count for a table."""
    with engine.connect() as conn:
        result = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}"))
        return result.scalar()


def upsert_dimension(engine, df: pd.DataFrame, table_name: str, primary_key: str) -> int:
    """
    Upsert dimension table data using ON CONFLICT with raw SQL.
    
    Args:
        engine: SQLAlchemy engine.
        df: DataFrame with dimension data.
        table_name: Target table name.
        primary_key: Primary key column name.
        
    Returns:
        Number of rows affected.
    """
    if df.empty:
        return 0
    
    columns = df.columns.tolist()
    placeholders = ", ".join([f":{col}" for col in columns])
    col_names = ", ".join(columns)
    
    # Build update columns (exclude primary key)
    update_cols = [c for c in columns if c != primary_key]
    update_clause = ", ".join([f"{col} = EXCLUDED.{col}" for col in update_cols])
    
    sql = f"""
        INSERT INTO {table_name} ({col_names})
        VALUES ({placeholders})
        ON CONFLICT ({primary_key}) DO UPDATE SET {update_clause}
    """
    
    records = df.to_dict(orient="records")
    
    with engine.begin() as conn:
        conn.execute(text(sql), records)
    
    return len(records)


def upsert_fact_table(engine, df: pd.DataFrame) -> int:
    """
    Upsert fact table data using ON CONFLICT on the business key (invoice_no, line_number).
    
    Args:
        engine: SQLAlchemy engine.
        df: DataFrame with fact data.
        
    Returns:
        Number of rows affected.
    """
    if df.empty:
        return 0
    
    columns = df.columns.tolist()
    placeholders = ", ".join([f":{col}" for col in columns])
    col_names = ", ".join(columns)
    
    # Business key for fact table is (invoice_no, line_number)
    update_cols = [c for c in columns if c not in ("invoice_no", "line_number")]
    update_clause = ", ".join([f"{col} = EXCLUDED.{col}" for col in update_cols])
    
    sql = f"""
        INSERT INTO FactSales ({col_names})
        VALUES ({placeholders})
        ON CONFLICT (invoice_no, line_number) DO UPDATE SET {update_clause}
    """
    
    records = df.to_dict(orient="records")
    
    with engine.begin() as conn:
        conn.execute(text(sql), records)
    
    return len(records)


def load_dimensions(engine, dims: dict) -> dict:
    """
    Load all dimension tables.
    
    Args:
        engine: SQLAlchemy engine.
        dims: Dictionary of dimension DataFrames.
        
    Returns:
        Dictionary with row counts for each dimension.
    """
    counts = {}
    
    # DimDate - PK is date_id
    if "dim_date" in dims:
        count = upsert_dimension(engine, dims["dim_date"], "DimDate", "date_id")
        counts["DimDate"] = count
        print(f"Loaded DimDate: {count} rows")
    
    # DimProduct - PK is product_id
    if "dim_product" in dims:
        count = upsert_dimension(engine, dims["dim_product"], "DimProduct", "product_id")
        counts["DimProduct"] = count
        print(f"Loaded DimProduct: {count} rows")
    
    # DimCountry - PK is country_id (must be before DimCustomer due to FK)
    if "dim_country" in dims:
        count = upsert_dimension(engine, dims["dim_country"], "DimCountry", "country_id")
        counts["DimCountry"] = count
        print(f"Loaded DimCountry: {count} rows")
    
    # DimCustomer - PK is customer_id
    if "dim_customer" in dims:
        count = upsert_dimension(engine, dims["dim_customer"], "DimCustomer", "customer_id")
        counts["DimCustomer"] = count
        print(f"Loaded DimCustomer: {count} rows")
    
    # DimRFMSegment - PK is segment_id
    if "dim_rfm_segment" in dims:
        count = upsert_dimension(engine, dims["dim_rfm_segment"], "DimRFMSegment", "segment_id")
        counts["DimRFMSegment"] = count
        print(f"Loaded DimRFMSegment: {count} rows")
    
    return counts


def load_fact_table(engine, fact_df: pd.DataFrame) -> int:
    """
    Load fact table with upsert logic.
    
    Args:
        engine: SQLAlchemy engine.
        fact_df: Fact table DataFrame.
        
    Returns:
        Number of rows loaded.
    """
    count = upsert_fact_table(engine, fact_df)
    print(f"Loaded FactSales: {count} rows")
    return count


def load_rfm(engine, rfm_df: pd.DataFrame) -> int:
    """
    Load RFM fact table with upsert logic.
    
    Args:
        engine: SQLAlchemy engine.
        rfm_df: RFM DataFrame with customer_id, scores, segment_id.
        
    Returns:
        Number of rows loaded.
    """
    if rfm_df.empty:
        return 0
    
    # Join with DimRFMSegment to get segment_id if not already present
    # For now assume segment_id is already in rfm_df
    
    columns = rfm_df.columns.tolist()
    placeholders = ", ".join([f":{col}" for col in columns])
    col_names = ", ".join(columns)
    
    # Business key is customer_id
    update_cols = [c for c in columns if c != "customer_id"]
    update_clause = ", ".join([f"{col} = EXCLUDED.{col}" for col in update_cols])
    
    sql = f"""
        INSERT INTO FactRFM ({col_names})
        VALUES ({placeholders})
        ON CONFLICT (customer_id) DO UPDATE SET {update_clause}
    """
    
    records = rfm_df.to_dict(orient="records")
    
    with engine.begin() as conn:
        conn.execute(text(sql), records)
    
    count = len(records)
    print(f"Loaded FactRFM: {count} rows")
    return count


def validate_load(engine, expected_counts: dict) -> bool:
    """
    Validate that loaded row counts match expected counts.
    
    Args:
        engine: SQLAlchemy engine.
        expected_counts: Dictionary of expected row counts per table.
        
    Returns:
        True if validation passes, False otherwise.
    """
    print("\nValidating row counts...")
    all_passed = True
    
    for table_name, expected_count in expected_counts.items():
        actual_count = get_row_count(engine, table_name)
        if actual_count == expected_count:
            print(f"  {table_name}: PASS (expected={expected_count}, actual={actual_count})")
        else:
            print(f"  {table_name}: FAIL (expected={expected_count}, actual={actual_count})")
            all_passed = False
    
    return all_passed


def run_etl_load(dims: dict, fact_df: pd.DataFrame, rfm_df: pd.DataFrame = None) -> bool:
    """
    Run the complete load process.
    
    Args:
        dims: Dictionary of dimension DataFrames.
        fact_df: Fact table DataFrame.
        rfm_df: Optional RFM DataFrame.
        
    Returns:
        True if load and validation successful, False otherwise.
    """
    engine = get_engine()
    
    try:
        # Create schema
        create_schema(engine)
        
        # Load dimensions
        dim_counts = load_dimensions(engine, dims)
        
        # Load fact table
        fact_count = load_fact_table(engine, fact_df)
        
        # Load RFM if provided
        rfm_count = 0
        if rfm_df is not None:
            rfm_count = load_rfm(engine, rfm_df)
        
        # Validate
        expected_counts = {**dim_counts, "FactSales": fact_count}
        if rfm_df is not None:
            expected_counts["FactRFM"] = rfm_count
        success = validate_load(engine, expected_counts)
        
        if success:
            print("\nETL Load completed successfully!")
        else:
            print("\nETL Load completed with validation errors!")
        
        return success
        
    except Exception as e:
        print(f"ETL Load failed: {e}")
        raise
    finally:
        engine.dispose()


if __name__ == "__main__":
    # Test load (requires database)
    print("Load module ready. Run via pipeline.py")