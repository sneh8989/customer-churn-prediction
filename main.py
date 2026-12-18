"""Customer churn data engineering pipeline."""

import json
from pathlib import Path

from src.data_loader import (
    load_data,
    verify_source_integrity,
)
from src.data_validator import validate_data
from src.database import (
    initialize_database,
    ingest_customers,
    get_database_summary,
)
from src.business_analysis import run_business_analysis


BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = (
    BASE_DIR / "data" / "raw" / "telco_customer_churn.csv"
)

REPORT_PATH = (
    BASE_DIR / "outputs" / "data_quality_report.json"
)

DATABASE_PATH = (
    BASE_DIR / "data" / "database" / "customers.db"
)

SCHEMA_PATH = BASE_DIR / "sql" / "schema.sql"

BUSINESS_QUERIES_PATH = (
    BASE_DIR / "sql" / "business_queries.sql"
)

SQL_OUTPUT_DIR = BASE_DIR / "outputs" / "sql"


def main() -> None:
    """Execute the complete customer churn data pipeline."""

    print("=" * 60)
    print("CUSTOMER CHURN PREDICTION")
    print("AIML-006: Data Engineering Pipeline")
    print("=" * 60)

    # Step 1: Verify source integrity.
    original_hash = verify_source_integrity(DATASET_PATH)

    print("\n[1/7] Dataset integrity: PASS")
    print(f"SHA-256: {original_hash}")

    # Step 2: Load dataset.
    records = load_data(DATASET_PATH)

    print("\n[2/7] Dataset loaded successfully")
    print(f"Total records: {len(records)}")

    # Step 3: Validate dataset.
    valid_records, report = validate_data(records)

    print("\n[3/7] Data validation completed")
    print(f"Valid records: {len(valid_records)}")
    print(f"Rejected records: {report['rejected_records']}")
    print(f"Duplicate IDs: {report['duplicate_id_count']}")

    print("\nMissing values:")

    for column, count in report["missing_values"].items():
        if count > 0:
            print(f"  {column}: {count}")

    # Step 4: Generate quality report.
    final_hash = verify_source_integrity(DATASET_PATH)

    report["raw_dataset_modified"] = (
        original_hash != final_hash
    )

    report["source_sha256"] = original_hash

    REPORT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with REPORT_PATH.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\n[4/7] Data quality report generated")
    print(f"Report: {REPORT_PATH.relative_to(BASE_DIR)}")
    print(f"Data quality score: {report['data_quality_score']}%")

    # Step 5: Initialize SQLite.
    initialize_database(
        DATABASE_PATH,
        SCHEMA_PATH,
    )

    print("\n[5/7] SQLite database initialized")
    print(f"Database: {DATABASE_PATH.relative_to(BASE_DIR)}")

    # Step 6: Ingest validated records.
    inserted_records = ingest_customers(
        DATABASE_PATH,
        valid_records,
    )

    summary = get_database_summary(DATABASE_PATH)

    print("\n[6/7] Database ingestion completed")
    print(f"Imported records: {inserted_records}")
    print(f"Total customers: {summary['total_customers']}")
    print(f"Unique customers: {summary['unique_customers']}")
    print(f"Churned customers: {summary['churned_customers']}")
    print(f"Retained customers: {summary['retained_customers']}")
    print(f"NULL TotalCharges: {summary['missing_total_charges']}")

    # Step 7: Execute SQL business analysis.
    print("\n[7/7] Executing SQL business analysis")

    results = run_business_analysis(
        DATABASE_PATH,
        BUSINESS_QUERIES_PATH,
        SQL_OUTPUT_DIR,
    )

    print(f"Total SQL queries executed: {len(results)}")

    print("\n" + "=" * 60)
    print("PIPELINE COMPLETED SUCCESSFULLY")
    print("=" * 60)


if __name__ == "__main__":
    main()