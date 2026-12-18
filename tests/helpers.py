"""Shared test fixtures for the customer churn project."""

import csv
from pathlib import Path

from src.data_loader import EXPECTED_COLUMNS


ROOT_DIR = Path(__file__).resolve().parents[1]

SCHEMA_PATH = ROOT_DIR / "sql" / "schema.sql"

QUERIES_PATH = ROOT_DIR / "sql" / "business_queries.sql"

DATASET_PATH = (
    ROOT_DIR / "data" / "raw" / "telco_customer_churn.csv"
)


def make_customer(**changes) -> dict:
    """Create a synthetic customer record for testing."""

    record = {
        "customerID": "TEST-001",
        "gender": "Female",
        "SeniorCitizen": "0",
        "Partner": "Yes",
        "Dependents": "No",
        "tenure": "12",
        "PhoneService": "Yes",
        "MultipleLines": "No",
        "InternetService": "DSL",
        "OnlineSecurity": "Yes",
        "OnlineBackup": "No",
        "DeviceProtection": "No",
        "TechSupport": "Yes",
        "StreamingTV": "No",
        "StreamingMovies": "No",
        "Contract": "One year",
        "PaperlessBilling": "Yes",
        "PaymentMethod": "Electronic check",
        "MonthlyCharges": "50.00",
        "TotalCharges": "600.00",
        "Churn": "No",
    }

    record.update(changes)

    return record


def write_test_csv(path: Path, records: list[dict]) -> None:
    """Write temporary synthetic records to a CSV file."""

    with path.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=EXPECTED_COLUMNS,
        )

        writer.writeheader()
        writer.writerows(records)