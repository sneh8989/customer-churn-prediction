"""Customer churn data engineering pipeline."""

import json
from pathlib import Path

from src.data_loader import (
    load_data,
    verify_source_integrity,
)
from src.data_validator import validate_data


BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = (
    BASE_DIR / "data" / "raw" / "telco_customer_churn.csv"
)

REPORT_PATH = (
    BASE_DIR / "outputs" / "data_quality_report.json"
)


def main() -> None:
    """Execute the data loading and validation pipeline."""

    print("=" * 60)
    print("CUSTOMER CHURN PREDICTION")
    print("AIML-006: Data Engineering Pipeline")
    print("=" * 60)

    # Step 1: Verify dataset integrity.
    original_hash = verify_source_integrity(DATASET_PATH)

    print("\n[1/4] Dataset integrity: PASS")
    print(f"SHA-256: {original_hash}")

    # Step 2: Load raw dataset.
    records = load_data(DATASET_PATH)

    print("\n[2/4] Dataset loaded successfully")
    print(f"Total records: {len(records)}")

    # Step 3: Validate records.
    valid_records, report = validate_data(records)

    print("\n[3/4] Data validation completed")
    print(f"Valid records: {len(valid_records)}")
    print(f"Rejected records: {report['rejected_records']}")
    print(f"Duplicate IDs: {report['duplicate_id_count']}")

    print("\nMissing values:")

    for column, count in report["missing_values"].items():
        if count > 0:
            print(f"  {column}: {count}")

    # Confirm the source remained unchanged.
    final_hash = verify_source_integrity(DATASET_PATH)

    report["raw_dataset_modified"] = (
        original_hash != final_hash
    )

    report["source_sha256"] = original_hash

    # Step 4: Save quality report.
    REPORT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with REPORT_PATH.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\n[4/4] Data quality report generated")
    print(f"Report: {REPORT_PATH.relative_to(BASE_DIR)}")
    print(f"Data quality score: {report['data_quality_score']}%")
    print(f"Raw dataset modified: {report['raw_dataset_modified']}")

    print("\n" + "=" * 60)
    print("PIPELINE COMPLETED SUCCESSFULLY")
    print("=" * 60)


if __name__ == "__main__":
    main()