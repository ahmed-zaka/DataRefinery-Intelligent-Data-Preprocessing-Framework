# DataRefinery Intelligent Data Preprocessing Framework

A production-ready Python Data Cleaning & Preprocessing Pipeline for the NYC 311 Service Requests dataset.

## Project Structure

```
├── data
│   ├── cleaned             # Processed datasets
│   └── raw                 # Raw datasets (e.g. 311_Service_Requests...)
├── reports                 # Generated text/HTML reports and visualizations
├── src                     # Source code modules
│   ├── cleaner.py          # Data cleaning logic
│   ├── outlier_detector.py # Outlier detection (IQR)
│   ├── report_generator.py # Report generation logic
│   ├── validator.py        # Constraint validation
│   └── visualizer.py       # Matplotlib/Seaborn visualizations
├── tests                   # Pytest test cases
├── config.json             # Configuration for columns, thresholds, etc.
├── main.py                 # Application entry point / CLI
├── requirements.txt        # Python dependencies
└── README.md               # Project documentation
```

## Setup Instructions

1. **Open the project in VS Code**.
2. **Create a Python Virtual Environment**:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
3. **Install Dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```
4. **Run the Pipeline**:
   ```powershell
   python main.py --input "data/raw/311_Service_Requests_from_2020_to_Present.csv"
   ```

## Running Tests

To run the automated test suite:
```powershell
pytest tests/ -v
```

## Outputs

After a successful run, check:
- `data/cleaned/` for the cleaned `.csv` file.
- `reports/` for a `.txt` summary, `ydata-profiling` HTML report, and `*.png` visualizations.
- `pipeline.log` in the root folder for execution logs.
