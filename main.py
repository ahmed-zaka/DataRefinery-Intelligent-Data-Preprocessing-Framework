import argparse
import logging
import json
import os
import pandas as pd

from src.cleaner import DataCleaner
from src.validator import DataValidator
from src.outlier_detector import OutlierDetector
from src.report_generator import ReportGenerator
from src.visualizer import DataVisualizer

def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler("pipeline.log"),
            logging.StreamHandler()
        ]
    )

def main():
    setup_logging()
    logger = logging.getLogger(__name__)
    
    parser = argparse.ArgumentParser(description="NYC 311 Data Cleaning & Preprocessing Pipeline")
    parser.add_argument("--input", type=str, required=True, help="Path to the raw CSV dataset")
    parser.add_argument("--config", type=str, default="config.json", help="Path to config file")
    parser.add_argument("--output", type=str, default="data/cleaned/cleaned_dataset.csv", help="Output path for cleaned CSV")
    
    args = parser.parse_args()
    
    if not os.path.exists(args.input):
        logger.error(f"Input file not found: {args.input}")
        return

    # Load configuration
    try:
        with open(args.config, "r") as f:
            config = json.load(f)
    except Exception as e:
        logger.error(f"Error reading config: {e}")
        return

    logger.info(f"Loading data from {args.input} (this may take a while...)")
    # Using low_memory=False to avoid DtypeWarnings, or specifying types if known
    df = pd.read_csv(args.input, low_memory=False)
    
    # 1. Cleaning
    cleaner = DataCleaner(config)
    df_cleaned = cleaner.clean(df)
    
    # 2. Validation
    validator = DataValidator(config)
    df_validated = validator.validate(df_cleaned)
    
    # 3. Outlier Detection
    outlier_detector = OutlierDetector(config)
    df_final = outlier_detector.detect_iqr_outliers(df_validated)
    
    # 4. Save Cleaned Data
    logger.info(f"Saving cleaned dataset to {args.output}...")
    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    df_final.to_csv(args.output, index=False)
    logger.info("Dataset saved successfully.")
    
    # 5. Visualizations
    visualizer = DataVisualizer()
    visualizer.generate_all_plots(df_final, config.get("numeric_columns", []))
    
    # 6. Reports
    reporter = ReportGenerator()
    reporter.generate_txt_report(cleaner.stats, validator.stats, outlier_detector.stats)
    reporter.generate_html_report(df_final)
    
    logger.info("Pipeline execution completed successfully!")

if __name__ == "__main__":
    main()
