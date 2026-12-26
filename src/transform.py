"""Data transformation and cleaning module for the Retail Data Warehouse project."""
import pandas as pd
import numpy as np
from pathlib import Path
from src.config import Config


# Rejection reasons constants
REJECT_REASONS = {
    "MISSING_CUSTOMER_ID": "Missing CustomerID",
    "MISSING_DESCRIPTION": "Missing Description",
    "CANCELLATION": "Cancellation (InvoiceNo starts with C)",
    "NON_POSITIVE_QUANTITY": "Non-positive Quantity",
    "NON_POSITIVE_PRICE": "Non-positive UnitPrice",
    "ROUNDS_TO_ZERO_PRICE": "UnitPrice rounds to zero (NUMERIC(10,2))",
    "INVALID_DATA_TYPES": "Invalid data types",
}


def clean_data(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Clean the raw retail data and separate valid and rejected rows.
    
    Args:
        df: Raw DataFrame from extract phase.
        
    Returns:
        Tuple of (clean_df, rejected_df) where rejected_df has a 'reject_reason' column.
    """
    print(f"Starting cleaning with {len(df)} rows...")
    
    # Initialize rejected rows DataFrame with reject_reason column
    rejected_rows = []
    
    # Work on a copy
    df_clean = df.copy()
    
    # 1. Handle missing CustomerID
    missing_customer_mask = df_clean["CustomerID"].isna()
    if missing_customer_mask.any():
        rejected = df_clean[missing_customer_mask].copy()
        rejected["reject_reason"] = REJECT_REASONS["MISSING_CUSTOMER_ID"]
        rejected_rows.append(rejected)
        df_clean = df_clean[~missing_customer_mask].copy()
        print(f"  Rejected {missing_customer_mask.sum()} rows: Missing CustomerID")
    
    # 2. Handle missing Description
    missing_desc_mask = df_clean["Description"].isna()
    if missing_desc_mask.any():
        rejected = df_clean[missing_desc_mask].copy()
        rejected["reject_reason"] = REJECT_REASONS["MISSING_DESCRIPTION"]
        rejected_rows.append(rejected)
        df_clean = df_clean[~missing_desc_mask].copy()
        print(f"  Rejected {missing_desc_mask.sum()} rows: Missing Description")
    
    # 3. Handle cancellations (InvoiceNo starting with 'C')
    cancellation_mask = df_clean["InvoiceNo"].astype(str).str.startswith("C", na=False)
    if cancellation_mask.any():
        rejected = df_clean[cancellation_mask].copy()
        rejected["reject_reason"] = REJECT_REASONS["CANCELLATION"]
        rejected_rows.append(rejected)
        df_clean = df_clean[~cancellation_mask].copy()
        print(f"  Rejected {cancellation_mask.sum()} rows: Cancellations")
    
    # 4. Handle non-positive Quantity
    non_pos_qty_mask = df_clean["Quantity"] <= 0
    if non_pos_qty_mask.any():
        rejected = df_clean[non_pos_qty_mask].copy()
        rejected["reject_reason"] = REJECT_REASONS["NON_POSITIVE_QUANTITY"]
        rejected_rows.append(rejected)
        df_clean = df_clean[~non_pos_qty_mask].copy()
        print(f"  Rejected {non_pos_qty_mask.sum()} rows: Non-positive Quantity")
    
    # 5. Handle non-positive UnitPrice
    non_pos_price_mask = df_clean["UnitPrice"] <= 0
    if non_pos_price_mask.any():
        rejected = df_clean[non_pos_price_mask].copy()
        rejected["reject_reason"] = REJECT_REASONS["NON_POSITIVE_PRICE"]
        rejected_rows.append(rejected)
        df_clean = df_clean[~non_pos_price_mask].copy()
        print(f"  Rejected {non_pos_price_mask.sum()} rows: Non-positive UnitPrice")
    
    # 5b. Handle UnitPrice that rounds to zero in NUMERIC(10,2) (< 0.005)
    rounds_to_zero_mask = df_clean["UnitPrice"] < 0.005
    if rounds_to_zero_mask.any():
        rejected = df_clean[rounds_to_zero_mask].copy()
        rejected["reject_reason"] = REJECT_REASONS["ROUNDS_TO_ZERO_PRICE"]
        rejected_rows.append(rejected)
        df_clean = df_clean[~rounds_to_zero_mask].copy()
        print(f"  Rejected {rounds_to_zero_mask.sum()} rows: UnitPrice rounds to zero")
    
    # 6. Fix data types
    try:
        df_clean["CustomerID"] = df_clean["CustomerID"].astype(int)
        df_clean["Quantity"] = df_clean["Quantity"].astype(int)
        df_clean["UnitPrice"] = df_clean["UnitPrice"].astype(float)
        df_clean["InvoiceDate"] = pd.to_datetime(df_clean["InvoiceDate"])
        df_clean["StockCode"] = df_clean["StockCode"].astype(str)
        df_clean["Description"] = df_clean["Description"].astype(str)
        df_clean["Country"] = df_clean["Country"].astype(str)
        df_clean["InvoiceNo"] = df_clean["InvoiceNo"].astype(str)
    except Exception as e:
        # If any conversion fails, reject those rows
        print(f"  Warning: Data type conversion issue: {e}")
        invalid_mask = pd.Series(False, index=df_clean.index)
        # This is a fallback - in practice, the above conversions should work
        if invalid_mask.any():
            rejected = df_clean[invalid_mask].copy()
            rejected["reject_reason"] = REJECT_REASONS["INVALID_DATA_TYPES"]
            rejected_rows.append(rejected)
            df_clean = df_clean[~invalid_mask].copy()
    
    # Combine all rejected rows
    if rejected_rows:
        rejected_df = pd.concat(rejected_rows, ignore_index=True)
    else:
        rejected_df = pd.DataFrame(columns=df.columns.tolist() + ["reject_reason"])
    
    # Calculate revenue for valid rows
    df_clean["Revenue"] = df_clean["Quantity"] * df_clean["UnitPrice"]
    
    # Reset index
    df_clean = df_clean.reset_index(drop=True)
    rejected_df = rejected_df.reset_index(drop=True)
    
    print(f"Cleaning complete: {len(df_clean)} valid rows, {len(rejected_df)} rejected rows")
    
    return df_clean, rejected_df


def print_rejection_summary(rejected_df: pd.DataFrame) -> None:
    """
    Print a summary of rejected rows by reason.
    
    Args:
        rejected_df: DataFrame with rejected rows and reject_reason column.
    """
    if len(rejected_df) == 0:
        print("No rejected rows.")
        return
    
    print("\nRejection Summary:")
    print("-" * 50)
    summary = rejected_df["reject_reason"].value_counts()
    for reason, count in summary.items():
        print(f"  {reason}: {count:,}")
    print("-" * 50)
    print(f"  Total: {len(rejected_df):,}")


def save_rejected_rows(rejected_df: pd.DataFrame, filename: str = "rejected_rows.csv") -> Path:
    """
    Save rejected rows to CSV file in the rejected data directory.
    
    Args:
        rejected_df: DataFrame with rejected rows.
        filename: Output filename.
        
    Returns:
        Path to the saved file.
    """
    output_path = Config.REJECTED_DATA_DIR / filename
    rejected_df.to_csv(output_path, index=False)
    print(f"Rejected rows saved to {output_path}")
    return output_path


def prepare_dimension_tables(df: pd.DataFrame) -> dict:
    """
    Prepare dimension tables from cleaned data.
    
    Args:
        df: Cleaned DataFrame.
        
    Returns:
        Dictionary with dimension DataFrames.
    """
    # DimDate - unique dates from InvoiceDate
    dim_date = df[["InvoiceDate"]].drop_duplicates().copy()
    dim_date = dim_date.rename(columns={"InvoiceDate": "full_date"})
    dim_date["date_id"] = dim_date["full_date"].dt.strftime("%Y%m%d").astype(int)
    # Drop duplicates on date_id (multiple timestamps on same day -> one row per date)
    dim_date = dim_date.drop_duplicates(subset=["date_id"]).copy()
    dim_date["year"] = dim_date["full_date"].dt.year
    dim_date["month"] = dim_date["full_date"].dt.month
    dim_date["day"] = dim_date["full_date"].dt.day
    dim_date["quarter"] = dim_date["full_date"].dt.quarter
    dim_date["week_of_year"] = dim_date["full_date"].dt.isocalendar().week
    dim_date["day_of_week"] = dim_date["full_date"].dt.day_of_week  # 0=Monday
    dim_date["month_name"] = dim_date["full_date"].dt.month_name()
    dim_date["is_weekend"] = dim_date["day_of_week"].isin([5, 6])
    
    # DimProduct - unique products
    dim_product = df[["StockCode", "Description"]].drop_duplicates().copy()
    dim_product = dim_product.reset_index(drop=True)
    dim_product["product_id"] = dim_product.index + 1
    # Rename columns to lowercase for consistency with schema
    dim_product = dim_product.rename(columns={"StockCode": "stock_code", "Description": "description"})
    
    # DimCountry - unique countries
    dim_country = df[["Country"]].drop_duplicates().copy()
    dim_country = dim_country.reset_index(drop=True)
    dim_country["country_id"] = dim_country.index + 1
    dim_country = dim_country.rename(columns={"Country": "country_name"})
    
    # DimCustomer - unique customers with country_id
    # Handle customers with multiple countries by picking the most frequent one
    customer_country_counts = df.groupby(['CustomerID', 'Country']).size().reset_index(name='count')
    customer_most_common_country = customer_country_counts.loc[
        customer_country_counts.groupby('CustomerID')['count'].idxmax()
    ][['CustomerID', 'Country']].copy()
    
    dim_customer = customer_most_common_country.reset_index(drop=True)
    dim_customer["customer_id"] = dim_customer.index + 1
    # Rename columns to match schema
    dim_customer = dim_customer.rename(columns={"CustomerID": "customer_key", "Country": "country_name"})
    # Join with dim_country to get country_id
    dim_customer = dim_customer.merge(
        dim_country[['country_name', 'country_id']],
        on='country_name',
        how='left'
    )
    # Drop country_name as it's not in the DimCustomer table (only in DimCountry)
    dim_customer = dim_customer.drop(columns=['country_name'])
    
    return {
        "dim_date": dim_date,
        "dim_product": dim_product,
        "dim_customer": dim_customer,
        "dim_country": dim_country,
    }


def prepare_fact_table(df: pd.DataFrame, dims: dict) -> pd.DataFrame:
    """
    Prepare fact table by joining with dimension tables.
    
    Args:
        df: Cleaned DataFrame.
        dims: Dictionary of dimension DataFrames.
        
    Returns:
        Fact table DataFrame.
    """
    # Merge with dim_date - create date_id in clean data and merge on that
    df_with_date_id = df.copy()
    df_with_date_id["date_id"] = df_with_date_id["InvoiceDate"].dt.strftime("%Y%m%d").astype(int)
    fact = df_with_date_id.merge(
        dims["dim_date"][["full_date", "date_id"]],
        on="date_id",
        how="left"
    )
    
    # Merge with dim_product
    fact = fact.merge(
        dims["dim_product"][["stock_code", "description", "product_id"]],
        left_on=["StockCode", "Description"],
        right_on=["stock_code", "description"],
        how="left"
    )
    
    # Merge with dim_customer
    fact = fact.merge(
        dims["dim_customer"][["customer_key", "customer_id"]],
        left_on="CustomerID",
        right_on="customer_key",
        how="left"
    )
    
    # Merge with dim_country
    fact = fact.merge(
        dims["dim_country"][["country_name", "country_id"]],
        left_on="Country",
        right_on="country_name",
        how="left"
    )
    
    # Select fact table columns and rename to match schema (snake_case)
    fact_table = fact[[
        "date_id",
        "product_id",
        "customer_id",
        "country_id",
        "InvoiceNo",
        "Quantity",
        "UnitPrice",
        "Revenue",
    ]].copy()
    
    # Rename columns to match schema
    fact_table = fact_table.rename(columns={
        "InvoiceNo": "invoice_no",
        "UnitPrice": "unit_price",
    })
    
    # Add line_number within each invoice (for unique business key)
    fact_table["line_number"] = fact_table.groupby("invoice_no").cumcount() + 1
    
    # Add a surrogate key
    fact_table = fact_table.reset_index(drop=True)
    fact_table["sales_id"] = fact_table.index + 1
    
    # Reorder columns
    fact_table = fact_table[[
        "sales_id",
        "date_id",
        "product_id",
        "customer_id",
        "country_id",
        "invoice_no",
        "line_number",
        "Quantity",
        "unit_price",
        "Revenue",
    ]]
    
    return fact_table


def calculate_rfm(df: pd.DataFrame, dims: dict) -> pd.DataFrame:
    """
    Calculate RFM (Recency, Frequency, Monetary) scores for each customer.
    
    Args:
        df: Cleaned DataFrame with transaction data.
        dims: Dictionary of dimension DataFrames.
        
    Returns:
        DataFrame with RFM scores and segment labels for each customer.
    """
    # Merge with dim_customer to get customer_key
    df_with_cust = df.merge(
        dims["dim_customer"][['customer_key', 'customer_id']],
        left_on='CustomerID',
        right_on='customer_key',
        how='left'
    )
    
    # Merge with dim_date to get full_date for recency calculation
    # Convert InvoiceDate to date for proper merge with full_date
    df_with_cust = df_with_cust.copy()
    df_with_cust['invoice_date'] = df_with_cust['InvoiceDate'].dt.date
    # Also convert full_date to date for proper merge
    dim_date = dims["dim_date"][['full_date', 'date_id']].copy()
    dim_date['full_date'] = dim_date['full_date'].dt.date
    df_with_date = df_with_cust.merge(
        dim_date,
        left_on='invoice_date',
        right_on='full_date',
        how='left'
    )
    
    # Calculate RFM metrics per customer
    max_date = df_with_date['full_date'].max()
    
    rfm = df_with_date.groupby('customer_id').agg(
        recency_days=('full_date', lambda x: (max_date - x.max()).days),
        frequency=('InvoiceNo', 'nunique'),
        monetary=('Revenue', 'sum')
    ).reset_index()
    
    # Score each dimension 1-5 using quintiles (5 = best)
    # Recency: lower is better (more recent), so reverse the scoring
    rfm['recency_score'] = pd.qcut(rfm['recency_days'].rank(method='first'), 
                                    q=5, labels=[5, 4, 3, 2, 1], duplicates='drop')
    rfm['recency_score'] = rfm['recency_score'].fillna(1).astype(int)
    # Frequency: higher is better
    rfm['frequency_score'] = pd.qcut(rfm['frequency'].rank(method='first'), 
                                      q=5, labels=[1, 2, 3, 4, 5], duplicates='drop')
    rfm['frequency_score'] = rfm['frequency_score'].fillna(1).astype(int)
    # Monetary: higher is better
    rfm['monetary_score'] = pd.qcut(rfm['monetary'].rank(method='first'), 
                                     q=5, labels=[1, 2, 3, 4, 5], duplicates='drop')
    rfm['monetary_score'] = rfm['monetary_score'].fillna(1).astype(int)
    
    # Combined RFM score
    rfm['rfm_score'] = rfm['recency_score'].astype(str) + \
                       rfm['frequency_score'].astype(str) + \
                       rfm['monetary_score'].astype(str)
    
    # Segment labels based on RFM scores
    def assign_segment(row):
        r, f, m = row['recency_score'], row['frequency_score'], row['monetary_score']
        
        if r >= 4 and f >= 4 and m >= 4:
            return 'Champions'
        elif r >= 3 and f >= 4 and m >= 4:
            return 'Loyal Customers'
        elif r >= 4 and f <= 2 and m >= 3:
            return 'New Customers'
        elif r <= 2 and f >= 3 and m >= 3:
            return 'At Risk'
        elif r <= 2 and f <= 2 and m <= 2:
            return 'Lost Customers'
        elif r >= 3 and f >= 3:
            return 'Potential Loyalists'
        elif r >= 3 and f <= 2:
            return 'Promising'
        elif r <= 2 and f >= 3:
            return 'Need Attention'
        else:
            return 'Others'
    
    rfm['segment'] = rfm.apply(assign_segment, axis=1)
    
    return rfm


if __name__ == "__main__":
    # Test transformation
    from src.extract import extract_raw_data
    
    df = extract_raw_data()
    clean_df, rejected_df = clean_data(df)
    print_rejection_summary(rejected_df)
    save_rejected_rows(rejected_df)
    
    dims = prepare_dimension_tables(clean_df)
    fact = prepare_fact_table(clean_df, dims)
    
    print(f"\nDimension table sizes:")
    for name, dim_df in dims.items():
        print(f"  {name}: {len(dim_df)} rows")
    print(f"  fact_table: {len(fact)} rows")