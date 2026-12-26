"""Data extraction module for the Retail Data Warehouse project."""
import pandas as pd
from src.config import Config


def extract_raw_data() -> pd.DataFrame:
    """
    Extract raw data from the Excel file.
    
    Returns:
        DataFrame with raw retail data.
    """
    file_path = Config.RAW_DATA_FILE
    
    if not file_path.exists():
        raise FileNotFoundError(f"Raw data file not found at {file_path}")
    
    print(f"Extracting data from {file_path}...")
    df = pd.read_excel(file_path, engine="openpyxl")
    print(f"Extracted {len(df)} rows and {len(df.columns)} columns.")
    
    return df


def get_data_info(df: pd.DataFrame) -> dict:
    """
    Get basic information about the dataset.
    
    Args:
        df: Input DataFrame.
        
    Returns:
        Dictionary with data information.
    """
    return {
        "shape": df.shape,
        "columns": df.columns.tolist(),
        "dtypes": df.dtypes.to_dict(),
        "missing_values": df.isnull().sum().to_dict(),
        "memory_usage_mb": df.memory_usage(deep=True).sum() / 1024 / 1024,
    }


if __name__ == "__main__":
    # Test extraction
    df = extract_raw_data()
    info = get_data_info(df)
    print("\nData Info:")
    for key, value in info.items():
        print(f"  {key}: {value}")