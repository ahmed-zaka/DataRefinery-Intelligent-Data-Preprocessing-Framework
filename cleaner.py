import logging
import pandas as pd
import numpy as np
import re

logger = logging.getLogger(__name__)

class DataCleaner:
    """
    Handles data cleaning operations including dropping sparse columns, 
    removing duplicates, standardizing text, and imputing missing values.
    """
    def __init__(self, config: dict):
        self.config = config
        self.stats = {}

    def remove_sparse_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Removes columns with missing values exceeding the threshold."""
        threshold = self.config.get("missing_value_threshold", 0.95)
        missing_frac = df.isnull().mean()
        cols_to_drop = missing_frac[missing_frac > threshold].index.tolist()
        
        self.stats["dropped_columns"] = cols_to_drop
        if cols_to_drop:
            logger.info(f"Dropping columns with >{threshold*100}% missing values: {cols_to_drop}")
            df = df.drop(columns=cols_to_drop)
        return df

    def remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        """Removes duplicate rows."""
        initial_rows = len(df)
        df = df.drop_duplicates()
        dropped = initial_rows - len(df)
        self.stats["duplicates_removed"] = dropped
        logger.info(f"Removed {dropped} duplicate rows.")
        return df

    def convert_dates(self, df: pd.DataFrame) -> pd.DataFrame:
        """Converts specified columns to datetime objects."""
        date_cols = self.config.get("date_columns", [])
        for col in date_cols:
            if col in df.columns:
                logger.info(f"Converting column to datetime: {col}")
                # Using 'coerce' to set invalid parsing as NaT
                df[col] = pd.to_datetime(df[col], format='mixed', errors='coerce')
        return df

    def standardize_text(self, df: pd.DataFrame) -> pd.DataFrame:
        """Trims whitespace and converts string columns to title case."""
        text_cols = self.config.get("text_columns", [])
        for col in text_cols:
            if col in df.columns:
                logger.debug(f"Standardizing text in: {col}")
                df[col] = df[col].astype(str).str.strip().str.title()
                # Replace string 'Nan' back to actual NaN
                df[col] = df[col].replace('Nan', np.nan)
        return df

    def clean_zip_codes(self, df: pd.DataFrame) -> pd.DataFrame:
        """Cleans and standardizes zip codes to 5 digits."""
        zip_col = self.config.get("zip_code_column")
        if zip_col and zip_col in df.columns:
            logger.info(f"Cleaning zip codes in: {zip_col}")
            # Ensure string, extract first 5 consecutive digits
            df[zip_col] = df[zip_col].astype(str).apply(
                lambda x: re.search(r'\d{5}', x).group(0) if pd.notnull(x) and re.search(r'\d{5}', x) else np.nan
            )
        return df

    def impute_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Imputes missing values (median for numeric, mode for categorical)."""
        logger.info("Imputing missing values...")
        for col in df.columns:
            if df[col].dtype in ['int64', 'float64']:
                median_val = df[col].median()
                if pd.notnull(median_val):
                    df[col] = df[col].fillna(median_val)
            elif df[col].dtype == 'object':
                mode_val = df[col].mode()
                if not mode_val.empty:
                    df[col] = df[col].fillna(mode_val.iloc[0])
        return df

    def clean(self, df: pd.DataFrame) -> pd.DataFrame:
        """Executes the full cleaning pipeline."""
        logger.info("Starting Data Cleaning pipeline...")
        df_clean = df.copy()
        
        self.stats["initial_rows"] = len(df_clean)
        self.stats["initial_cols"] = len(df_clean.columns)
        self.stats["initial_missing"] = df_clean.isnull().sum().sum()
        
        df_clean = self.remove_sparse_columns(df_clean)
        df_clean = self.remove_duplicates(df_clean)
        df_clean = self.convert_dates(df_clean)
        df_clean = self.standardize_text(df_clean)
        df_clean = self.clean_zip_codes(df_clean)
        df_clean = self.impute_missing_values(df_clean)
        
        self.stats["final_rows"] = len(df_clean)
        self.stats["final_cols"] = len(df_clean.columns)
        self.stats["final_missing"] = df_clean.isnull().sum().sum()
        
        logger.info("Data Cleaning pipeline completed.")
        return df_clean
