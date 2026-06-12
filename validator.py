import logging
import pandas as pd

logger = logging.getLogger(__name__)

class DataValidator:
    """
    Validates data against specific constraints:
    - Closed Date >= Created Date
    - Latitude in [-90, 90]
    - Longitude in [-180, 180]
    Reports invalid records.
    """
    def __init__(self, config: dict):
        self.config = config
        self.stats = {}

    def validate_dates(self, df: pd.DataFrame) -> pd.DataFrame:
        """Checks if Closed Date is strictly greater than or equal to Created Date."""
        logger.info("Validating date constraints...")
        date_cols = self.config.get("date_columns", [])
        if "Created Date" in date_cols and "Closed Date" in date_cols:
            if "Created Date" in df.columns and "Closed Date" in df.columns:
                # Find invalid records where Closed < Created
                invalid_mask = df["Closed Date"] < df["Created Date"]
                invalid_count = invalid_mask.sum()
                self.stats["invalid_dates_count"] = int(invalid_count)
                logger.warning(f"Found {invalid_count} records where Closed Date < Created Date.")
                
                # Flag them
                df['is_valid_dates'] = ~invalid_mask
        return df

    def validate_coordinates(self, df: pd.DataFrame) -> pd.DataFrame:
        """Validates Latitude and Longitude bounds."""
        logger.info("Validating coordinate bounds...")
        lat_bounds = self.config.get("latitude_bounds", [-90, 90])
        lon_bounds = self.config.get("longitude_bounds", [-180, 180])
        
        invalid_lat_count = 0
        invalid_lon_count = 0
        
        if "Latitude" in df.columns:
            invalid_lat = (df["Latitude"] < lat_bounds[0]) | (df["Latitude"] > lat_bounds[1])
            invalid_lat_count = invalid_lat.sum()
            df['is_valid_latitude'] = ~invalid_lat
            
        if "Longitude" in df.columns:
            invalid_lon = (df["Longitude"] < lon_bounds[0]) | (df["Longitude"] > lon_bounds[1])
            invalid_lon_count = invalid_lon.sum()
            df['is_valid_longitude'] = ~invalid_lon
            
        self.stats["invalid_latitude_count"] = int(invalid_lat_count)
        self.stats["invalid_longitude_count"] = int(invalid_lon_count)
        
        logger.warning(f"Found {invalid_lat_count} invalid Latitudes and {invalid_lon_count} invalid Longitudes.")
        return df

    def validate(self, df: pd.DataFrame) -> pd.DataFrame:
        """Runs all validations."""
        logger.info("Starting Data Validation...")
        df_validated = df.copy()
        
        df_validated = self.validate_dates(df_validated)
        df_validated = self.validate_coordinates(df_validated)
        
        logger.info("Data Validation completed.")
        return df_validated
