# pyrefly: ignore [missing-import]
import pytest
import pandas as pd
import numpy as np
from src.cleaner import DataCleaner

@pytest.fixture
def sample_config():
    return {
        "missing_value_threshold": 0.95,
        "date_columns": ["Created Date"],
        "text_columns": ["Complaint Type"],
        "zip_code_column": "Incident Zip"
    }

@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "Created Date": ["01/01/2020 12:00:00 AM", "invalid_date", "01/02/2020 12:00:00 AM", "01/02/2020 12:00:00 AM"],
        "Complaint Type": ["  noise  ", "HEAT/HOT WATER", "noise", "noise"],
        "Incident Zip": ["10001", "10002-1234", "ABC", "ABC"],
        "Value": [10, np.nan, 30, 30],
        "SparseCol": [np.nan, np.nan, np.nan, np.nan] # 100% missing
    })

def test_remove_sparse_columns(sample_config, sample_df):
    cleaner = DataCleaner(sample_config)
    df_clean = cleaner.remove_sparse_columns(sample_df.copy())
    assert "SparseCol" not in df_clean.columns
    assert "Value" in df_clean.columns

def test_remove_duplicates(sample_config, sample_df):
    cleaner = DataCleaner(sample_config)
    df_clean = cleaner.remove_duplicates(sample_df.copy())
    assert len(df_clean) == 3 # One duplicate row

def test_standardize_text(sample_config, sample_df):
    cleaner = DataCleaner(sample_config)
    df_clean = cleaner.standardize_text(sample_df.copy())
    assert df_clean["Complaint Type"].iloc[0] == "Noise"
    assert df_clean["Complaint Type"].iloc[1] == "Heat/Hot Water"

def test_clean_zip_codes(sample_config, sample_df):
    cleaner = DataCleaner(sample_config)
    df_clean = cleaner.clean_zip_codes(sample_df.copy())
    assert df_clean["Incident Zip"].iloc[0] == "10001"
    assert df_clean["Incident Zip"].iloc[1] == "10002"
    assert pd.isna(df_clean["Incident Zip"].iloc[2])

def test_impute_missing_values(sample_config, sample_df):
    cleaner = DataCleaner(sample_config)
    df_clean = cleaner.impute_missing_values(sample_df.copy())
    assert df_clean["Value"].isnull().sum() == 0
    assert df_clean["Value"].iloc[1] == 30.0 # Median of 10, 30, 30 is 30
