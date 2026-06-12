# pyrefly: ignore [missing-import]
import pytest
import pandas as pd
from src.outlier_detector import OutlierDetector

@pytest.fixture
def sample_config():
    return {
        "numeric_columns": ["Value"]
    }

@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "Value": [10, 12, 11, 13, 10, 12, 100, -50] # 100 and -50 are likely outliers
    })

def test_detect_iqr_outliers(sample_config, sample_df):
    detector = OutlierDetector(sample_config)
    df_out = detector.detect_iqr_outliers(sample_df.copy())
    
    assert "Value_is_outlier" in df_out.columns
    assert detector.stats["Value_outliers"] == 2
    assert df_out["Value_is_outlier"].tolist() == [False, False, False, False, False, False, True, True]
