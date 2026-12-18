"""Execute SQL business queries and export their results."""

import csv
import re
import sqlite3
from contextlib import closing
from pathlib import Path


def load_queries(sql_path: str | Path) -> dict[str, str]:
    """Load ten SQL queries using their comment markers."""

    sql_text = Path(sql_path).read_text(
        encoding="utf-8-sig"
    )

    parts = re.split(
        r"(?m)^-- (query_\d{2})[ \t]*$",
        sql_text,
    )

    if parts[0].strip():
        raise ValueError(
            "Unexpected content before first query marker."
        )

    queries = {
        name: statement.strip()
        for name, statement in zip(
            parts[1::2],
            parts[2::2],
        )
    }

    expected_names = [
        f"query_{number:02d}"
        for number in range(1, 11)
    ]

    if (
        len(parts) != 21
        or list(queries) != expected_names
    ):
        raise ValueError(
            "Expected exactly query_01 through query_10."
        )

    if any(not query for query in queries.values()):
        raise ValueError(
            "SQL queries must not be empty."
        )

    return queries


def run_business_analysis(
    db_path: str | Path,
    sql_path: str | Path,
    output_dir: str | Path,
) -> dict[str, int]:
    """Execute SQL queries and export results as CSV."""

    db_path = Path(db_path)
    output_dir = Path(output_dir)

    queries = load_queries(sql_path)

    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    results = {}

    # Open the database in read-only mode.
    database_uri = (
        db_path.resolve().as_uri() + "?mode=ro"
    )

    with closing(
        sqlite3.connect(database_uri, uri=True)
    ) as connection:

        connection.execute("PRAGMA query_only = ON")

        for query_name, sql in queries.items():

            cursor = connection.execute(sql)

            if cursor.description is None:
                raise ValueError(
                    f"{query_name} did not return results."
                )

            column_names = [
                column[0]
                for column in cursor.description
            ]

            rows = cursor.fetchall()

            results[query_name] = (
                column_names,
                rows,
            )

    # Export only after all queries execute successfully.
    summary = {}

    for query_name, (headers, rows) in results.items():

        output_path = (
            output_dir / f"{query_name}.csv"
        )

        with output_path.open(
            "w",
            encoding="utf-8",
            newline="",
        ) as file:

            writer = csv.writer(file)

            writer.writerow(headers)
            writer.writerows(rows)

        summary[query_name] = len(rows)

        print(
            f"PASS: {query_name} | "
            f"{len(rows)} rows | "
            f"{output_path.name}"
        )

    return summary


if __name__ == "__main__":

    base_dir = Path(__file__).resolve().parents[1]

    results = run_business_analysis(
        base_dir / "data" / "database" / "customers.db",
        base_dir / "sql" / "business_queries.sql",
        base_dir / "outputs" / "sql",
    )

    print(f"\nTotal queries executed: {len(results)}")