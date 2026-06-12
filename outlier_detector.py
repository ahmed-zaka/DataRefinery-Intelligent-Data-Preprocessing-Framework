import logging
import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)

class OutlierDetector:
    """
    Detects outliers in numerical columns using the Interquartile Range (IQR) method.
    Flags outliers without deleting them.
    """
    def __init__(self, config: dict):
        self.config = config
        self.stats = {}

    def detect_iqr_outliers(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculates IQR and flags outliers for each numeric column."""
        logger.info("Starting Outlier Detection...")
        df_out = df.copy()
        num_cols = self.config.get("numeric_columns", [])
        
        for col in num_cols:
            if col in df_out.columns:
                # Ensure it's numeric before calculating quantiles
                if pd.api.types.is_numeric_dtype(df_out[col]):
                    Q1 = df_out[col].quantile(0.25)
                    Q3 = df_out[col].quantile(0.75)
                    IQR = Q3 - Q1
                    
                    lower_bound = Q1 - 1.5 * IQR
                    upper_bound = Q3 + 1.5 * IQR
                    
                    outlier_mask = (df_out[col] < lower_bound) | (df_out[col] > upper_bound)
                    outlier_count = outlier_mask.sum()
                    
                    # Flag outliers
                    flag_col = f"{col}_is_outlier"
                    df_out[flag_col] = outlier_mask
                    
                    self.stats[f"{col}_outliers"] = int(outlier_count)
                    logger.info(f"Detected {outlier_count} outliers in column '{col}'.")
                else:
                    logger.warning(f"Column '{col}' is not numeric, skipping outlier detection.")
        
        logger.info("Outlier Detection completed.")
        return df_out
