"""Customer churn data engineering command-line interface."""

import argparse
import csv
import json
import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

from src.data_loader import (
    EXPECTED_COLUMNS,
    load_dataframe,
    verify_source_integrity,
)

from src.data_validator import validate_dataframe

from src.database import (
    initialize_database,
    ingest_raw_customers,
    get_database_summary,
)

from src.business_analysis import (
    load_queries,
    run_business_analysis,
)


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


def prepare_source(
    dataset_path: Path,
) -> tuple[pd.DataFrame, dict]:
    """Verify, load and validate the raw dataset."""

    original_hash = verify_source_integrity(
        dataset_path
    )

    dataframe = load_dataframe(
        dataset_path
    )

    valid_dataframe, report = validate_dataframe(
        dataframe
    )

    final_hash = verify_source_integrity(
        dataset_path
    )

    # Clearly describe accepted missing values.
    report["accepted_missing_total_charges"] = report.pop(
        "nullable_total_charges"
    )

    report["source_sha256"] = original_hash

    report["raw_dataset_modified"] = (
        original_hash != final_hash
    )

    return valid_dataframe, report


def ingest_pipeline(
    dataset_path: Path = DATASET_PATH,
    database_path: Path = DATABASE_PATH,
    schema_path: Path = SCHEMA_PATH,
    report_path: Path = REPORT_PATH,
) -> dict:
    """Validate the source and import raw customer records."""

    print("\n[INGEST] Starting data ingestion")

    valid_dataframe, report = prepare_source(
        dataset_path
    )

    print("Dataset integrity: PASS")
    print(f"Total records: {report['total_records']}")
    print(f"Accepted records: {report['valid_records']}")
    print(f"Rejected records: {report['rejected_records']}")

    print(f"Blank values: {report['total_blank_values']}")
    print(f"Null values: {report['total_null_values']}")

    print(
        f"Duplicate rows: {report['duplicate_row_count']}"
    )

    print(
        f"Duplicate IDs: {report['duplicate_id_count']}"
    )

    print(
        "Record acceptance rate: "
        f"{report['record_acceptance_rate_pct']}%"
    )

    # Initialize the raw table and analytical view.
    initialize_database(
        database_path,
        schema_path,
    )

    # Import the original accepted DataFrame values.
    imported_records = ingest_raw_customers(
        database_path,
        valid_dataframe,
    )

    # Save the data quality report after ingestion succeeds.
    report_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with report_path.open(
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            report,
            file,
            indent=4,
        )

    summary = get_database_summary(
        database_path
    )

    print(f"Imported records: {imported_records}")
    print(f"Unique customers: {summary['unique_customers']}")
    print(f"Blank TotalCharges: {summary['blank_total_charges']}")

    print("[INGEST] Completed successfully")

    return summary


def analyze_pipeline(
    database_path: Path = DATABASE_PATH,
    query_path: Path = BUSINESS_QUERIES_PATH,
    output_dir: Path = SQL_OUTPUT_DIR,
) -> dict:
    """Execute business queries without modifying the database."""

    print("\n[ANALYZE] Starting SQL business analysis")

    if not database_path.is_file():

        raise FileNotFoundError(
            "Database not found. Run --ingest first."
        )

    results = run_business_analysis(
        database_path,
        query_path,
        output_dir,
    )

    print(
        f"Total SQL queries executed: {len(results)}"
    )

    print("[ANALYZE] Completed successfully")

    return results


def verify_pipeline(
    dataset_path: Path = DATASET_PATH,
    database_path: Path = DATABASE_PATH,
    report_path: Path = REPORT_PATH,
    query_path: Path = BUSINESS_QUERIES_PATH,
    output_dir: Path = SQL_OUTPUT_DIR,
) -> dict:
    """Verify existing artifacts without modifying them."""

    print("\n[VERIFY] Starting read-only verification")

    # Verify dataset integrity and expected accepted records.
    expected_dataframe, expected_report = prepare_source(
        dataset_path
    )

    print("PASS: Raw dataset integrity")

    # Check the existing data quality report.
    if not report_path.is_file():

        raise FileNotFoundError(
            "Data quality report not found. Run --ingest first."
        )

    with report_path.open(
        "r",
        encoding="utf-8",
    ) as file:

        saved_report = json.load(file)

    if saved_report != expected_report:

        raise RuntimeError(
            "Saved data quality report does not match the source."
        )

    print("PASS: Data quality report matches source")

    # Never create a missing database during verification.
    if not database_path.is_file():

        raise FileNotFoundError(
            "Database not found. Run --ingest first."
        )

    database_uri = (
        database_path.resolve().as_uri() + "?mode=ro"
    )

    queries = load_queries(query_path)

    expected_files = {
        f"{name}.csv"
        for name in queries
    }

    actual_files = {
        path.name
        for path in output_dir.glob("query_*.csv")
    }

    if actual_files != expected_files:

        raise RuntimeError(
            "SQL report files are missing or unexpected. "
            "Run --analyze."
        )

    with closing(
        sqlite3.connect(
            database_uri,
            uri=True,
        )
    ) as connection:

        connection.execute(
            "PRAGMA query_only = ON"
        )

        integrity_results = connection.execute(
            "PRAGMA integrity_check"
        ).fetchall()

        if integrity_results != [("ok",)]:

            raise RuntimeError(
                "SQLite integrity check failed."
            )

        print("PASS: SQLite database integrity")

        # Verify that the raw table and analytical view exist.
        database_objects = dict(
            connection.execute(
                """
                SELECT name, type
                FROM sqlite_master
                WHERE name IN (
                    'customers_raw',
                    'customers'
                )
                """
            ).fetchall()
        )

        expected_objects = {
            "customers_raw": "table",
            "customers": "view",
        }

        if database_objects != expected_objects:

            raise RuntimeError(
                "Unexpected database schema."
            )

        print("PASS: Raw staging table and analytical view")

        # Read the actual raw staging contents.
        actual_dataframe = pd.read_sql_query(
            "SELECT * FROM customers_raw",
            connection,
        ).astype("string")

        if (
            list(actual_dataframe.columns)
            != list(EXPECTED_COLUMNS)
        ):

            raise RuntimeError(
                "Raw database column mismatch."
            )

        expected_sorted = expected_dataframe.sort_values(
            "customerID"
        ).reset_index(drop=True)

        actual_sorted = actual_dataframe.sort_values(
            "customerID"
        ).reset_index(drop=True)

        if not expected_sorted.equals(actual_sorted):

            raise RuntimeError(
                "Raw database contents differ from the source."
            )

        print("PASS: Exact raw customer values preserved")

        # Compare existing SQL CSV reports with fresh read-only results.
        for query_name, sql in queries.items():

            cursor = connection.execute(sql)

            headers = [
                column[0]
                for column in cursor.description
            ]

            expected_rows = [headers]

            for row in cursor.fetchall():

                expected_rows.append([
                    "" if value is None else str(value)
                    for value in row
                ])

            output_path = (
                output_dir / f"{query_name}.csv"
            )

            with output_path.open(
                "r",
                encoding="utf-8",
                newline="",
            ) as file:

                actual_rows = list(
                    csv.reader(file)
                )

            if actual_rows != expected_rows:

                raise RuntimeError(
                    f"SQL report mismatch: {query_name}"
                )

            print(
                f"PASS: {query_name}.csv"
            )

    summary = get_database_summary(
        database_path
    )

    if (
        summary["total_customers"]
        != len(expected_dataframe)
    ):

        raise RuntimeError(
            "Database customer count mismatch."
        )

    if (
        summary["unique_customers"]
        != summary["total_customers"]
    ):

        raise RuntimeError(
            "Duplicate customer records detected."
        )

    print("PASS: Customer count and uniqueness")
    print(f"Verified records: {summary['total_customers']}")
    print(f"Verified SQL queries: {len(queries)}")

    print("[VERIFY] All existing artifacts passed")

    return summary


def main(argv=None) -> None:
    """Handle command-line execution modes."""

    parser = argparse.ArgumentParser(
        description=(
            "AIML-006 Customer Churn Data Engineering Pipeline"
        )
    )

    modes = parser.add_mutually_exclusive_group()

    modes.add_argument(
        "--ingest",
        action="store_true",
        help="Validate and import the raw customer dataset.",
    )

    modes.add_argument(
        "--analyze",
        action="store_true",
        help="Execute SQL business queries and export CSV files.",
    )

    modes.add_argument(
        "--verify",
        action="store_true",
        help="Verify existing artifacts without modifying them.",
    )

    args = parser.parse_args(argv)

    print("=" * 60)
    print("CUSTOMER CHURN PREDICTION")
    print("AIML-006: Data Engineering Pipeline")
    print("=" * 60)

    if args.ingest:

        ingest_pipeline()

    elif args.analyze:

        analyze_pipeline()

    elif args.verify:

        verify_pipeline()

    else:

        ingest_pipeline()
        analyze_pipeline()
        verify_pipeline()

    print("\n" + "=" * 60)
    print("REQUESTED OPERATION COMPLETED SUCCESSFULLY")
    print("=" * 60)


if __name__ == "__main__":
    main()