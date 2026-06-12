# pyrefly: ignore [missing-import]
import pytest
import pandas as pd
from src.validator import DataValidator

@pytest.fixture
def sample_config():
    return {
        "date_columns": ["Created Date", "Closed Date"],
        "latitude_bounds": [-90, 90],
        "longitude_bounds": [-180, 180]
    }

@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "Created Date": pd.to_datetime(["2020-01-01", "2020-01-02", "2020-01-03"]),
        "Closed Date": pd.to_datetime(["2020-01-02", "2020-01-01", "2020-01-03"]), # Row 1 is invalid (Closed < Created)
        "Latitude": [40.7, 95.0, -40.0], # Row 1 is invalid (>90)
        "Longitude": [-74.0, -74.0, -190.0] # Row 2 is invalid (<-180)
    })

def test_validate_dates(sample_config, sample_df):
    validator = DataValidator(sample_config)
    df_val = validator.validate_dates(sample_df.copy())
    
    assert validator.stats["invalid_dates_count"] == 1
    assert df_val["is_valid_dates"].tolist() == [True, False, True]

def test_validate_coordinates(sample_config, sample_df):
    validator = DataValidator(sample_config)
    df_val = validator.validate_coordinates(sample_df.copy())
    
    assert validator.stats["invalid_latitude_count"] == 1
    assert validator.stats["invalid_longitude_count"] == 1
    assert df_val["is_valid_latitude"].tolist() == [True, False, True]
    assert df_val["is_valid_longitude"].tolist() == [True, True, False]
