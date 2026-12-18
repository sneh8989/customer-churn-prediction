# Customer Churn Prediction

An end-to-end customer churn data engineering, business analytics and future machine learning project.

## AIML-006 — Data Engineering and Business Analysis

This phase establishes a validated, reproducible data foundation for future exploratory analysis and predictive modelling. It does not train a churn prediction model.

## Verified Results

| Metric | Result |
|---|---:|
| Source records | 7,043 |
| Source columns | 21 |
| Accepted records | 7,043 |
| Rejected records | 0 |
| Blank values | 11 |
| Null values | 0 |
| Duplicate rows | 0 |
| Duplicate customer IDs | 0 |
| SQLite raw records | 7,043 |
| Churned customers | 1,869 |
| Retained customers | 5,174 |
| Overall churn rate | 26.54% |
| Assigned SQL queries | 10/10 |
| Supplemental SQL queries | 3/3 |
| Automated tests | 53 passed, 6 subtests passed |
| Raw values preserved | True |
| Read-only verification | Passed |

The 100% record acceptance rate does not mean every field is populated. Eleven whitespace-only TotalCharges fields are valid for zero-tenure customers and remain text in raw staging.

## Technology Stack

- Python 3.14.4
- Pandas 3.1.2
- SQLite 3.50.4
- SQL
- Pytest 9.2.0
- Git and GitHub

Exact installed Python dependencies are recorded in requirements.txt.

## Data Architecture

Raw CSV -> SHA-256 verification -> CSV structural checks -> Pandas string DataFrame -> Quality validation -> SQLite customers_raw table -> customers analytical view -> SQL CSV exports -> read-only artifact verification

Every accepted raw field is preserved in customers_raw as original text or a genuine null where applicable. The customers view converts tenure, SeniorCitizen and MonthlyCharges for analysis, while TotalCharges remains unmodified. Permanent data cleaning is deferred to AIML-007.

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
│   ├── business_analysis.py
│   └── independent_practice.py
├── sql/
│   ├── schema.sql
│   ├── business_queries.sql
│   ├── supplemental_queries.sql
│   └── independent_queries.sql
├── outputs/
│   ├── data_quality_report.json
│   └── sql/
│       ├── query_01.csv ... query_10.csv
│       └── supplemental/
│           └── supplemental_01.csv ... supplemental_03.csv
├── tests/
│   ├── __init__.py
│   ├── helpers.py
│   ├── test_data_loader.py
│   ├── test_data_validator.py
│   ├── test_database.py
│   ├── test_business_analysis.py
│   └── test_requirement_compliance.py
├── docs/
│   ├── BUSINESS_REQUIREMENTS.md
│   ├── DATA_DICTIONARY.md
│   └── DAY_6_REPORT.md
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Reproducible Setup

Commands below target Windows PowerShell.

### 1. Clone and create the virtual environment

```powershell
git clone https://github.com/sneh8989/customer-churn-prediction.git
cd customer-churn-prediction
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Use the corrected revision for all commands; before the corrective pull request is merged, switch to fix/aiml-006-requirement-compliance.

### 2. Download the original dataset

```powershell
New-Item -ItemType Directory -Force -Path data/raw
curl.exe --fail --location "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv" --output "data/raw/telco_customer_churn.csv"
```

SHA-256 is verified before ingestion. The downloaded CSV and generated SQLite database are ignored by Git; the reports and generation code are tracked.

### 3. Execute the pipeline

```powershell
python main.py
```

For existing installations with the previous generated customers table, back up the legacy database and rerun ingestion. The corrected initializer rejects the legacy schema instead of silently overwriting it.

## CLI Execution Modes

| Command | Operation |
|---|---|
| python main.py | Ingest, analyze and verify |
| python main.py --ingest | Validate and replace the raw SQLite snapshot; generate quality JSON |
| python main.py --analyze | Read-only SQL analysis; generate 10 assigned and 3 supplemental CSVs |
| python main.py --verify | Verify source checksum, quality report, database integrity and contents, and all CSVs without rewriting artifacts |
| python main.py --help | Show argument documentation |

The three modes are mutually exclusive.

## Assigned SQL Queries

1. Total customer count
2. Churned and retained counts
3. Overall churn percentage
4. Churn by contract type
5. Average and total monthly charges by churn status
6. Churn by internet service
7. Churn by payment method
8. Churn by senior citizen status
9. Churn by tenure group
10. Top ten churned customers by monthly charges

Supplemental SQL analyses cover monthly charge bands, technical support and paperless billing. These do not replace any assigned query.

## Testing

```powershell
python -m pytest tests -v
python -m pip check
python -m compileall -q src tests main.py
python main.py --verify
```

The suite contains 30 existing tests executed via Pytest and 23 native Pytest cases, including isolated temporary datasets, parameterized validation, transactional ingestion, CLI dispatch, read-only verification, tamper detection and supplemental output checks. The actual dataset integration checks require downloading the source first.

## Business Insights

- Month-to-month contract customers exhibit 42.71% churn, compared with 2.83% for two-year contracts.
- Customers with tenure of 0–12 months exhibit 47.44% churn, compared with 9.51% for 49+ months.
- Fiber optic customers exhibit 41.89% churn.
- Electronic check users exhibit 45.29% churn.
- Customers without technical support exhibit 41.64% churn.

These results are descriptive associations, not established causes. Combined monthly charges associated with churned customers are not confirmed lost revenue.

## Documentation

- [Business Requirements](docs/BUSINESS_REQUIREMENTS.md)
- [Dataset Source](data/DATA_SOURCE.md)
- [Data Dictionary](docs/DATA_DICTIONARY.md)
- [Day 6 Report](docs/DAY_6_REPORT.md)

## Independent Coding

The intern supplied a Pandas blank-value counting function and three SQL queries in src/independent_practice.py and sql/independent_queries.sql. Their outputs and source were reviewed; independent authorship and final learning approval remain subject to the mentor's assessment.

## Dataset Attribution

IBM Telco Customer Churn sample dataset: https://github.com/IBM/telco-customer-churn-on-icp4d

## Author

Sneh Kheni
