"""Main ETL pipeline orchestration for the Retail Data Warehouse project."""
import sys
from src.config import Config
from src.extract import extract_raw_data
from src.transform import (
    clean_data,
    print_rejection_summary,
    save_rejected_rows,
    prepare_dimension_tables,
    prepare_fact_table,
    calculate_rfm,
)
from src.load import run_etl_load


def run_pipeline() -> bool:
    """
    Run the complete ETL pipeline.
    
    Returns:
        True if pipeline succeeds, False otherwise.
    """
    print("=" * 60)
    print("RETAIL DATA WAREHOUSE - ETL PIPELINE")
    print("=" * 60)
    
    try:
        # Validate configuration
        Config.validate()
        print("Configuration validated.")
        
        # Phase 1: Extract
        print("\n[1/5] EXTRACTING DATA...")
        raw_df = extract_raw_data()
        
        # Phase 2: Transform
        print("\n[2/5] TRANSFORMING DATA...")
        clean_df, rejected_df = clean_data(raw_df)
        print_rejection_summary(rejected_df)
        save_rejected_rows(rejected_df)
        
        # Prepare dimension and fact tables
        print("\n[3/5] PREPARING DIMENSION AND FACT TABLES...")
        dims = prepare_dimension_tables(clean_df)
        fact_df = prepare_fact_table(clean_df, dims)
        
        # Phase 3: Calculate RFM
        print("\n[4/5] CALCULATING RFM SEGMENTATION...")
        rfm_df = calculate_rfm(clean_df, dims)
        
        # Prepare RFM segment lookup table
        segments = rfm_df[['segment']].drop_duplicates().reset_index(drop=True)
        segments['segment_id'] = segments.index + 1
        segments['segment_description'] = segments['segment'].apply(get_segment_description)
        
        # Merge segment_id into rfm_df before renaming
        rfm_df = rfm_df.merge(segments[['segment', 'segment_id']], on='segment', how='left')
        
        # Create dim_rfm_segment with renamed columns for schema
        dims['dim_rfm_segment'] = segments[['segment_id', 'segment', 'segment_description']].rename(
            columns={'segment': 'segment_name'}
        )
        
        # Drop segment column from rfm_df (not needed in fact table)
        rfm_df = rfm_df.drop(columns=['segment'])
        
        # Phase 4: Load
        print("\n[5/5] LOADING DATA TO DATABASE...")
        success = run_etl_load(dims, fact_df, rfm_df)
        
        if success:
            print("\nPIPELINE COMPLETED SUCCESSFULLY!")
            print("=" * 60)
            return True
        else:
            print("\nPIPELINE COMPLETED WITH ERRORS!")
            print("=" * 60)
            return False
            
    except Exception as e:
        print(f"\nPIPELINE FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def get_segment_description(segment: str) -> str:
    """Get description for RFM segment."""
    descriptions = {
        'Champions': 'Recent, frequent, high-value customers - your best customers',
        'Loyal Customers': 'Consistent buyers with good recent activity and high value',
        'New Customers': 'Recent first-time or early buyers with potential',
        'Promising': 'Recent buyers with low frequency but potential to grow',
        'Potential Loyalists': 'Good frequency and recency, building monetary value',
        'Need Attention': 'Previously good customers showing decreased activity',
        'At Risk': 'Haven\'t purchased recently but were previously valuable',
        'Lost Customers': 'Long inactive, low frequency, low value - unlikely to return',
        'Others': 'Customers not fitting into primary segments',
    }
    return descriptions.get(segment, 'No description available')


if __name__ == "__main__":
    success = run_pipeline()
    sys.exit(0 if success else 1)