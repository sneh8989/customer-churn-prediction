"""Execute and verify reproducible SQL business reports."""

import csv
import re
import sqlite3
from contextlib import closing
from pathlib import Path


def load_queries(
    sql_path: str | Path,
    expected_count: int = 10,
    prefix: str = "query",
) -> dict[str, str]:
    """Load named SQL queries from a SQL file."""

    sql_text = Path(sql_path).read_text(
        encoding="utf-8-sig"
    )

    pattern = (
        rf"(?m)^-- ({re.escape(prefix)}_\d{{2}})[ \t]*$"
    )

    parts = re.split(
        pattern,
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
        f"{prefix}_{number:02d}"
        for number in range(1, expected_count + 1)
    ]

    if (
        len(parts) != expected_count * 2 + 1
        or list(queries) != expected_names
    ):

        raise ValueError(
            f"Expected exactly {expected_count} {prefix} statements."
        )

    if any(
        not query for query in queries.values()
    ):

        raise ValueError(
            "SQL queries must not be empty."
        )

    return queries


def run_business_analysis(
    db_path: str | Path,
    sql_path: str | Path,
    output_dir: str | Path,
    expected_count: int = 10,
    prefix: str = "query",
) -> dict[str, int]:
    """Execute SQL using a read-only database and export CSV reports."""

    db_path = Path(db_path)
    output_dir = Path(output_dir)

    queries = load_queries(
        sql_path,
        expected_count,
        prefix,
    )

    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    results = {}

    database_uri = (
        db_path.resolve().as_uri() + "?mode=ro"
    )

    with closing(
        sqlite3.connect(database_uri, uri=True)
    ) as connection:

        connection.execute(
            "PRAGMA query_only = ON"
        )

        for query_name, sql in queries.items():

            cursor = connection.execute(sql)

            if cursor.description is None:

                raise ValueError(
                    f"{query_name} did not return results."
                )

            headers = [
                column[0]
                for column in cursor.description
            ]

            rows = cursor.fetchall()

            results[query_name] = (
                headers,
                rows,
            )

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


def verify_query_exports(
    connection: sqlite3.Connection,
    sql_path: str | Path,
    output_dir: str | Path,
    expected_count: int = 10,
    prefix: str = "query",
) -> int:
    """Compare existing CSV exports against read-only SQL results."""

    output_dir = Path(output_dir)

    queries = load_queries(
        sql_path,
        expected_count,
        prefix,
    )

    expected_files = {
        f"{name}.csv"
        for name in queries
    }

    actual_files = {
        path.name
        for path in output_dir.glob(
            f"{prefix}_*.csv"
        )
    }

    if expected_files != actual_files:

        raise RuntimeError(
            f"Missing or unexpected {prefix} report files."
        )

    for query_name, sql in queries.items():

        cursor = connection.execute(sql)

        if cursor.description is None:

            raise RuntimeError(
                f"{query_name} did not return results."
            )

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

            actual_rows = list(csv.reader(file))

        if actual_rows != expected_rows:

            raise RuntimeError(
                f"SQL report mismatch: {query_name}"
            )

        print(
            f"PASS: {query_name}.csv"
        )

    return len(queries)


if __name__ == "__main__":

    base_dir = Path(__file__).resolve().parents[1]

    results = run_business_analysis(
        base_dir / "data" / "database" / "customers.db",
        base_dir / "sql" / "business_queries.sql",
        base_dir / "outputs" / "sql",
    )

    print(
        f"\nAssigned SQL queries executed: {len(results)}"
    )