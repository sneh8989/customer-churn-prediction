# Customer Churn Prediction

An end-to-end customer churn data engineering,
business analytics and machine learning project.

## AIML-006 — Data Engineering and Business Analysis

This phase establishes a reliable data foundation for
future customer churn prediction models.

## Project Results

| Metric | Result |
|---|---:|
| Customer Records | 7,043 |
| Dataset Columns | 21 |
| Valid Records | 7,043 |
| Rejected Records | 0 |
| Duplicate Customer IDs | 0 |
| Missing TotalCharges | 11 |
| Churned Customers | 1,869 |
| Retained Customers | 5,174 |
| Overall Churn Rate | 26.54% |
| SQL Queries Executed | 10 |
| Automated Tests Passed | 30/30 |

## Technology Stack

- Python 3.14.4
- SQLite 3.50.4
- SQL
- unittest
- Git and GitHub

No external Python libraries are required for AIML-006.

## Project Architecture

Raw CSV
  -> Source Integrity Verification
  -> Data Loading
  -> Data Validation
  -> SQLite Database
  -> SQL Business Analysis
  -> CSV Reports

## Project Structure

```text
customer-churn-prediction/
├── data/
│   ├── raw/
│   ├── database/
│   └── DATA_SOURCE.md
├── src/
│   ├── __init__.py
│   ├── data_loader.py
│   ├── data_validator.py
│   ├── database.py
│   └── business_analysis.py
├── sql/
│   ├── schema.sql
│   └── business_queries.sql
├── outputs/
│   ├── data_quality_report.json
│   └── sql/
│       └── query_01.csv ... query_10.csv
├── tests/
│   ├── __init__.py
│   ├── helpers.py
│   ├── test_data_loader.py
│   ├── test_data_validator.py
│   ├── test_database.py
│   └── test_business_analysis.py
├── docs/
│   ├── BUSINESS_REQUIREMENTS.md
│   ├── DATA_DICTIONARY.md
│   └── DAY_6_REPORT.md
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

### 1. Clone the repository

```powershell
git clone https://github.com/sneh8989/customer-churn-prediction.git

cd customer-churn-prediction
```

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv

.\.venv\Scripts\Activate.ps1
```

### 3. Install requirements

```powershell
python -m pip install -r requirements.txt
```

### 4. Download the raw dataset

```powershell
New-Item -ItemType Directory -Force -Path data/raw

curl.exe --fail --location "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv" --output "data/raw/telco_customer_churn.csv"
```

The pipeline verifies the SHA-256 checksum before loading
the dataset.

### 5. Run the complete pipeline

```powershell
python main.py
```

The pipeline automatically generates:

- SQLite customer database
- JSON data quality report
- Ten SQL business analysis CSV reports

### 6. Run automated tests

```powershell
python -m unittest discover -s tests -v
```

## Data Engineering Features

- SHA-256 source integrity verification
- Enforcement of the expected 21-column schema
- Missing-value detection
- Duplicate customer ID detection
- Numeric and categorical validation
- Preservation of raw source data
- Transactional SQLite ingestion
- Repeatable database generation without duplicates
- Read-only SQL business analysis
- Reproducible CSV exports

## Key Business Insights

- Month-to-month customers have a 42.71% churn rate.
- Customers with tenure of 0–12 months have a 47.44%
  churn rate.
- Fiber optic customers have a 41.89% churn rate.
- Electronic check users have a 45.29% churn rate.
- Customers without technical support have a 41.64%
  churn rate.

These findings represent observed associations and do
not establish causation.

## Documentation

- [Business Requirements](docs/BUSINESS_REQUIREMENTS.md)
- [Dataset Source](data/DATA_SOURCE.md)
- [Data Dictionary](docs/DATA_DICTIONARY.md)
- [Day 6 Report](docs/DAY_6_REPORT.md)

## Dataset Attribution

IBM Telco Customer Churn sample dataset.

Source:
https://github.com/IBM/telco-customer-churn-on-icp4d

The raw dataset and generated SQLite database are
excluded from Git. Both can be reproduced using the
documented setup procedure.

## Future Development

- Exploratory data analysis
- Feature engineering
- Machine learning model training
- Model evaluation and optimization
- Prediction API
- Deployment

## Author

Sneh Kheni