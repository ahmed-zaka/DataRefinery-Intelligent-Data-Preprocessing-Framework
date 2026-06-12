import logging
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

logger = logging.getLogger(__name__)

class DataVisualizer:
    """
    Generates and saves visualizations.
    """
    def __init__(self, output_dir: str = "reports"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        sns.set_theme(style="whitegrid")

    def plot_missing_values(self, df: pd.DataFrame, filename: str = "missing_values.png"):
        logger.info("Plotting missing values...")
        plt.figure(figsize=(12, 6))
        missing = df.isnull().sum()
        missing = missing[missing > 0].sort_values(ascending=False)
        
        if not missing.empty:
            sns.barplot(x=missing.values, y=missing.index, palette="viridis")
            plt.title("Missing Values per Column")
            plt.xlabel("Count of Missing Values")
            plt.ylabel("Columns")
            plt.tight_layout()
            plt.savefig(os.path.join(self.output_dir, filename))
        plt.close()

    def plot_complaint_types(self, df: pd.DataFrame, filename: str = "complaint_types.png"):
        logger.info("Plotting complaint types...")
        if "Complaint Type" in df.columns:
            plt.figure(figsize=(12, 6))
            top_complaints = df["Complaint Type"].value_counts().head(10)
            sns.barplot(x=top_complaints.values, y=top_complaints.index, palette="magma")
            plt.title("Top 10 Complaint Types")
            plt.xlabel("Count")
            plt.ylabel("Complaint Type")
            plt.tight_layout()
            plt.savefig(os.path.join(self.output_dir, filename))
            plt.close()

    def plot_boroughs(self, df: pd.DataFrame, filename: str = "borough_distribution.png"):
        logger.info("Plotting borough distribution...")
        if "Borough" in df.columns:
            plt.figure(figsize=(10, 6))
            boroughs = df["Borough"].value_counts()
            sns.barplot(x=boroughs.index, y=boroughs.values, palette="coolwarm")
            plt.title("Complaints by Borough")
            plt.xlabel("Borough")
            plt.ylabel("Count")
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.savefig(os.path.join(self.output_dir, filename))
            plt.close()

    def plot_outliers(self, df: pd.DataFrame, numeric_cols: list, filename: str = "outliers_boxplot.png"):
        logger.info("Plotting outlier boxplots...")
        available_cols = [col for col in numeric_cols if col in df.columns and pd.api.types.is_numeric_dtype(df[col])]
        
        if available_cols:
            plt.figure(figsize=(12, 6))
            df_melted = df[available_cols].melt(var_name="Feature", value_name="Value")
            sns.boxplot(x="Feature", y="Value", data=df_melted, palette="Set2")
            plt.title("Boxplot of Numerical Features")
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.savefig(os.path.join(self.output_dir, filename))
            plt.close()

    def generate_all_plots(self, df: pd.DataFrame, numeric_cols: list):
        self.plot_missing_values(df)
        self.plot_complaint_types(df)
        self.plot_boroughs(df)
        self.plot_outliers(df, numeric_cols)
