"""SQLite database initialization and customer ingestion."""

import sqlite3
from contextlib import closing
from pathlib import Path

from src.data_loader import EXPECTED_COLUMNS


def initialize_database(
    db_path: str | Path,
    schema_path: str | Path,
) -> None:
    """Create the SQLite database and its schema."""

    db_path = Path(db_path)
    schema_path = Path(schema_path)

    db_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    schema = schema_path.read_text(
        encoding="utf-8-sig"
    )

    with closing(sqlite3.connect(db_path)) as connection:
        connection.executescript(schema)


def ingest_customers(
    db_path: str | Path,
    records: list[dict],
) -> int:
    """Replace database contents with the validated dataset."""

    if not records:
        raise ValueError(
            "Cannot ingest an empty customer dataset."
        )

    columns = ", ".join(EXPECTED_COLUMNS)

    placeholders = ", ".join(
        "?" for _ in EXPECTED_COLUMNS
    )

    insert_query = f"""
        INSERT INTO customers ({columns})
        VALUES ({placeholders})
    """

    values = [
        tuple(
            record[column]
            for column in EXPECTED_COLUMNS
        )
        for record in records
    ]

    with closing(sqlite3.connect(db_path)) as connection:

        # Both operations belong to one transaction.
        with connection:

            # Remove old records before importing the snapshot.
            connection.execute(
                "DELETE FROM customers"
            )

            connection.executemany(
                insert_query,
                values,
            )

            total = connection.execute(
                "SELECT COUNT(*) FROM customers"
            ).fetchone()[0]

            if total != len(records):
                raise RuntimeError(
                    "Database record count mismatch."
                )

    return total


def get_database_summary(
    db_path: str | Path,
) -> dict:
    """Return database integrity and customer statistics."""

    query = """
        SELECT
            COUNT(*) AS total_customers,
            COUNT(DISTINCT customerID) AS unique_customers,
            COUNT(CASE WHEN Churn = 'Yes' THEN 1 END)
                AS churned_customers,
            COUNT(CASE WHEN Churn = 'No' THEN 1 END)
                AS retained_customers,
            COUNT(CASE WHEN TotalCharges IS NULL THEN 1 END)
                AS missing_total_charges
        FROM customers
    """

    with closing(sqlite3.connect(db_path)) as connection:

        connection.row_factory = sqlite3.Row

        result = connection.execute(query).fetchone()

        return dict(result)