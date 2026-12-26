"""Configuration management for the Retail Data Warehouse project."""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class for database and application settings."""
    
    # Database configuration
    DATABASE_URL = os.getenv("DATABASE_URL")
    
    # Fallback to individual DB settings if DATABASE_URL not set
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = os.getenv("DB_PORT", "5432")
    DB_NAME = os.getenv("DB_NAME", "retail_dw")
    DB_USER = os.getenv("DB_USER", "postgres")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
    
    # Data paths
    BASE_DIR = Path(__file__).resolve().parent.parent
    RAW_DATA_DIR = BASE_DIR / "data" / "raw"
    REJECTED_DATA_DIR = BASE_DIR / "data" / "rejected"
    
    # Raw data file
    RAW_DATA_FILE = RAW_DATA_DIR / "Online Retail.xlsx"
    
    # ETL settings
    BATCH_SIZE = 10000
    
    @classmethod
    def get_database_url(cls) -> str:
        """Get the database URL, constructing from individual settings if needed."""
        if cls.DATABASE_URL:
            return cls.DATABASE_URL
        return f"postgresql://{cls.DB_USER}:{cls.DB_PASSWORD}@{cls.DB_HOST}:{cls.DB_PORT}/{cls.DB_NAME}"
    
    @classmethod
    def validate(cls) -> None:
        """Validate that required configuration is present."""
        if not cls.DATABASE_URL and not (cls.DB_USER and cls.DB_PASSWORD):
            raise ValueError(
                "Database configuration missing. Set DATABASE_URL or DB_USER/DB_PASSWORD in .env file."
            )

# Create rejected data directory if it doesn't exist
Config.REJECTED_DATA_DIR.mkdir(parents=True, exist_ok=True)