import logging
import pandas as pd
import json
import os

logger = logging.getLogger(__name__)

class ReportGenerator:
    """
    Generates text and HTML reports of the data pipeline execution.
    """
    def __init__(self, output_dir: str = "reports"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def generate_txt_report(self, cleaner_stats: dict, validator_stats: dict, outlier_stats: dict):
        """Generates a plain text report with before/after statistics."""
        logger.info("Generating TXT report...")
        report_path = os.path.join(self.output_dir, "pipeline_report.txt")
        
        with open(report_path, "w") as f:
            f.write("="*50 + "\n")
            f.write("DATA CLEANING & PREPROCESSING REPORT\n")
            f.write("="*50 + "\n\n")
            
            f.write("1. Data Cleaning Statistics\n")
            f.write("-" * 30 + "\n")
            f.write(f"Initial Rows: {cleaner_stats.get('initial_rows', 0)}\n")
            f.write(f"Final Rows: {cleaner_stats.get('final_rows', 0)}\n")
            f.write(f"Initial Columns: {cleaner_stats.get('initial_cols', 0)}\n")
            f.write(f"Final Columns: {cleaner_stats.get('final_cols', 0)}\n")
            f.write(f"Initial Missing Values: {cleaner_stats.get('initial_missing', 0)}\n")
            f.write(f"Final Missing Values: {cleaner_stats.get('final_missing', 0)}\n")
            f.write(f"Duplicates Removed: {cleaner_stats.get('duplicates_removed', 0)}\n")
            
            dropped_cols = cleaner_stats.get('dropped_columns', [])
            f.write(f"Columns Dropped (>95% missing): {len(dropped_cols)}\n")
            if dropped_cols:
                f.write(f"  - {', '.join(dropped_cols)}\n")
            f.write("\n")
            
            f.write("2. Validation Statistics\n")
            f.write("-" * 30 + "\n")
            f.write(f"Invalid Dates (Closed < Created): {validator_stats.get('invalid_dates_count', 0)}\n")
            f.write(f"Invalid Latitudes: {validator_stats.get('invalid_latitude_count', 0)}\n")
            f.write(f"Invalid Longitudes: {validator_stats.get('invalid_longitude_count', 0)}\n\n")
            
            f.write("3. Outlier Detection Statistics\n")
            f.write("-" * 30 + "\n")
            for key, val in outlier_stats.items():
                f.write(f"{key}: {val}\n")
                
        logger.info(f"TXT report saved to {report_path}")

    def generate_html_report(self, df: pd.DataFrame, sample_size: int = 10000):
        """Generates an HTML report using ydata-profiling."""
        logger.info("Generating ydata-profiling HTML report...")
        try:
            # pyrefly: ignore [missing-import]
            from ydata_profiling import ProfileReport
            
            # Use a sample to avoid memory issues with huge datasets
            if len(df) > sample_size:
                logger.info(f"Sampling {sample_size} rows for the profiling report.")
                df_sample = df.sample(n=sample_size, random_state=42)
            else:
                df_sample = df
                
            profile = ProfileReport(df_sample, title="NYC 311 Data Profiling Report", minimal=True)
            report_path = os.path.join(self.output_dir, "profiling_report.html")
            profile.to_file(report_path)
            logger.info(f"HTML report saved to {report_path}")
        except ImportError:
            logger.error("ydata-profiling is not installed. Please install it to generate HTML reports.")
        except Exception as e:
            logger.error(f"Error generating HTML report: {e}")
