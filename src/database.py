"""Raw SQLite staging and transactional customer ingestion."""

import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

from src.data_loader import EXPECTED_COLUMNS


def initialize_database(
    db_path: str | Path,
    schema_path: str | Path,
) -> None:
    """Initialize raw staging and analytical database view."""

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

        existing_object = connection.execute(
            """
            SELECT type
            FROM sqlite_master
            WHERE name = 'customers'
            """
        ).fetchone()

        if existing_object and existing_object[0] == "table":

            raise RuntimeError(
                "Legacy database schema detected. "
                "Back up the database before rebuilding."
            )

        connection.executescript(schema)


def ingest_raw_customers(
    db_path: str | Path,
    dataframe: pd.DataFrame,
) -> int:
    """Import validated raw DataFrame records without normalization."""

    if dataframe.empty:

        raise ValueError(
            "Cannot ingest an empty customer dataset."
        )

    if list(dataframe.columns) != list(EXPECTED_COLUMNS):

        raise ValueError(
            "Raw DataFrame schema mismatch."
        )

    columns = ", ".join(EXPECTED_COLUMNS)

    placeholders = ", ".join(
        "?" for _ in EXPECTED_COLUMNS
    )

    insert_query = f"""
        INSERT INTO customers_raw ({columns})
        VALUES ({placeholders})
    """

    values = []

    for row in dataframe.itertuples(
        index=False,
        name=None,
    ):

        raw_row = []

        for value in row:

            if pd.isna(value):

                raw_row.append(None)

            elif isinstance(value, str):

                raw_row.append(value)

            else:

                raise TypeError(
                    "Raw ingestion requires text or null values."
                )

        values.append(tuple(raw_row))

    with closing(sqlite3.connect(db_path)) as connection:

        with connection:

            connection.execute(
                "DELETE FROM customers_raw"
            )

            connection.executemany(
                insert_query,
                values,
            )

            total = connection.execute(
                "SELECT COUNT(*) FROM customers_raw"
            ).fetchone()[0]

            if total != len(dataframe):

                raise RuntimeError(
                    "Database record count mismatch."
                )

    return total


def ingest_customers(
    db_path: str | Path,
    records: list[dict],
) -> int:
    """Compatibility adapter for older tests and consumers."""

    if not records:

        raise ValueError(
            "Cannot ingest an empty customer dataset."
        )

    if any(
        set(record) != set(EXPECTED_COLUMNS)
        for record in records
    ):

        raise ValueError(
            "Customer record schema mismatch."
        )

    dataframe = pd.DataFrame(
        records,
        columns=EXPECTED_COLUMNS,
    ).astype("string")

    return ingest_raw_customers(
        db_path,
        dataframe,
    )


def get_database_summary(
    db_path: str | Path,
) -> dict:
    """Read database integrity and customer statistics."""

    db_path = Path(db_path)

    query = """
        SELECT
            COUNT(*) AS total_customers,

            COUNT(DISTINCT customerID)
                AS unique_customers,

            COUNT(CASE WHEN Churn = 'Yes' THEN 1 END)
                AS churned_customers,

            COUNT(CASE WHEN Churn = 'No' THEN 1 END)
                AS retained_customers,

            COUNT(
                CASE
                    WHEN TotalCharges IS NULL THEN 1
                END
            ) AS null_total_charges,

            COUNT(
                CASE
                    WHEN TotalCharges IS NOT NULL
                    AND trim(TotalCharges) = ''
                    THEN 1
                END
            ) AS blank_total_charges,

            COUNT(
                CASE
                    WHEN TotalCharges IS NULL
                    OR trim(TotalCharges) = ''
                    THEN 1
                END
            ) AS missing_total_charges

        FROM customers
    """

    database_uri = (
        db_path.resolve().as_uri() + "?mode=ro"
    )

    with closing(
        sqlite3.connect(database_uri, uri=True)
    ) as connection:

        connection.row_factory = sqlite3.Row

        result = connection.execute(
            query
        ).fetchone()

        return dict(result)