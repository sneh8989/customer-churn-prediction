"""Pytest-native tests for AIML-006 requirement compliance."""

import csv
import json
import sqlite3
from contextlib import closing

import pandas as pd
import pytest

import main as pipeline
import src.data_loader as loader

from src.data_validator import validate_dataframe

from src.database import (
    initialize_database,
    ingest_raw_customers,
    get_database_summary,
)

from src.business_analysis import (
    run_business_analysis,
)

from tests.helpers import (
    ROOT_DIR,
    SCHEMA_PATH,
    QUERIES_PATH,
    make_customer,
    write_test_csv,
)


SUPPLEMENTAL_PATH = (
    ROOT_DIR / "sql" / "supplemental_queries.sql"
)


@pytest.fixture
def pipeline_paths(tmp_path, monkeypatch):
    """Create isolated test data and artifact paths."""

    source = tmp_path / "customers.csv"

    records = [
        make_customer(
            customerID="TEST-001",
            MonthlyCharges="100.00",
            TotalCharges="1200.00",
            Churn="Yes",
        ),
        make_customer(
            customerID="TEST-002",
            Churn="No",
        ),
        make_customer(
            customerID="TEST-003",
            tenure="0",
            TotalCharges=" ",
            Churn="No",
        ),
    ]

    write_test_csv(
        source,
        records,
    )

    # Pin integrity checks to the synthetic test dataset.
    monkeypatch.setattr(
        loader,
        "EXPECTED_SHA256",
        loader.calculate_sha256(source),
    )

    return {
        "dataset_path": source,
        "database_path": tmp_path / "customers.db",
        "report_path": tmp_path / "data_quality_report.json",
        "output_dir": tmp_path / "sql",
        "supplemental_output_dir": (
            tmp_path / "sql" / "supplemental"
        ),
    }


def execute_ingestion(paths):
    """Execute ingestion using temporary test paths."""

    return pipeline.ingest_pipeline(
        dataset_path=paths["dataset_path"],
        database_path=paths["database_path"],
        schema_path=SCHEMA_PATH,
        report_path=paths["report_path"],
    )


def execute_analysis(paths):
    """Execute assigned and supplemental queries."""

    return pipeline.analyze_pipeline(
        database_path=paths["database_path"],
        query_path=QUERIES_PATH,
        output_dir=paths["output_dir"],
        supplemental_path=SUPPLEMENTAL_PATH,
        supplemental_output_dir=paths[
            "supplemental_output_dir"
        ],
    )


def execute_verification(paths):
    """Verify temporary artifacts."""

    return pipeline.verify_pipeline(
        dataset_path=paths["dataset_path"],
        database_path=paths["database_path"],
        report_path=paths["report_path"],
        query_path=QUERIES_PATH,
        output_dir=paths["output_dir"],
        supplemental_path=SUPPLEMENTAL_PATH,
        supplemental_output_dir=paths[
            "supplemental_output_dir"
        ],
    )


@pytest.fixture
def completed_pipeline(pipeline_paths):
    """Create all isolated pipeline artifacts."""

    execute_ingestion(pipeline_paths)
    execute_analysis(pipeline_paths)

    return pipeline_paths


def test_pandas_raw_loading(pipeline_paths):

    dataframe = loader.load_dataframe(
        pipeline_paths["dataset_path"]
    )

    assert isinstance(dataframe, pd.DataFrame)

    assert dataframe.shape == (3, 21)

    assert dataframe.iloc[0]["MonthlyCharges"] == "100.00"

    assert dataframe.iloc[2]["TotalCharges"] == " "

    assert dataframe["TotalCharges"].isna().sum() == 0


def test_separate_blank_and_null_counts():

    dataframe = pd.DataFrame(
        [
            make_customer(
                customerID="TEST-001",
                tenure="0",
                TotalCharges=" ",
            ),
            make_customer(
                customerID="TEST-002",
                tenure="0",
                TotalCharges=pd.NA,
            ),
        ],
        dtype="string",
    )

    original = dataframe.copy(deep=True)

    valid, report = validate_dataframe(dataframe)

    assert len(valid) == 2

    assert report["blank_values"]["TotalCharges"] == 1

    assert report["null_values"]["TotalCharges"] == 1

    assert report["missing_values"]["TotalCharges"] == 2

    assert dataframe.equals(original)

    assert valid.equals(original)


def test_duplicate_row_and_id_statistics():

    record = make_customer()

    changed_record = make_customer(
        MonthlyCharges="75.00"
    )

    dataframe = pd.DataFrame(
        [
            record,
            record.copy(),
            changed_record,
        ],
        dtype="string",
    )

    valid, report = validate_dataframe(dataframe)

    assert len(valid) == 1

    assert report["duplicate_row_count"] == 1

    assert report["duplicate_id_count"] == 1

    assert report["duplicate_id_occurrence_count"] == 2

    assert report["rejected_records"] == 2


@pytest.mark.parametrize(
    "changes",
    [
        {"Churn": "Unknown"},
        {"tenure": "-1"},
        {"MonthlyCharges": "nan"},
        {"TotalCharges": ""},
    ],
)
def test_invalid_customer_values(changes):

    dataframe = pd.DataFrame(
        [make_customer(**changes)],
        dtype="string",
    )

    valid, report = validate_dataframe(dataframe)

    assert valid.empty

    assert report["rejected_records"] == 1

    assert report["record_acceptance_rate_pct"] == 0.0


def test_raw_staging_exact_round_trip(completed_pipeline):

    paths = completed_pipeline

    source = loader.load_dataframe(
        paths["dataset_path"]
    )

    with closing(
        sqlite3.connect(paths["database_path"])
    ) as connection:

        restored = pd.read_sql_query(
            "SELECT * FROM customers_raw",
            connection,
        ).astype("string")

        storage_types = connection.execute(
            """
            SELECT DISTINCT typeof(TotalCharges)
            FROM customers_raw
            """
        ).fetchall()

    source = source.sort_values(
        "customerID"
    ).reset_index(drop=True)

    restored = restored.sort_values(
        "customerID"
    ).reset_index(drop=True)

    assert source.equals(restored)

    assert storage_types == [("text",)]


def test_repeatable_raw_ingestion(pipeline_paths):

    execute_ingestion(pipeline_paths)

    execute_ingestion(pipeline_paths)

    summary = get_database_summary(
        pipeline_paths["database_path"]
    )

    assert summary["total_customers"] == 3

    assert summary["unique_customers"] == 3

    assert summary["blank_total_charges"] == 1

    assert summary["null_total_charges"] == 0


@pytest.mark.parametrize(
    "arguments,expected_calls",
    [
        (["--ingest"], ["ingest"]),
        (["--analyze"], ["analyze"]),
        (["--verify"], ["verify"]),
        ([], ["ingest", "analyze", "verify"]),
    ],
)
def test_cli_dispatch(
    monkeypatch,
    arguments,
    expected_calls,
):

    calls = []

    monkeypatch.setattr(
        pipeline,
        "ingest_pipeline",
        lambda: calls.append("ingest"),
    )

    monkeypatch.setattr(
        pipeline,
        "analyze_pipeline",
        lambda: calls.append("analyze"),
    )

    monkeypatch.setattr(
        pipeline,
        "verify_pipeline",
        lambda: calls.append("verify"),
    )

    pipeline.main(arguments)

    assert calls == expected_calls


def test_conflicting_cli_modes_rejected():

    with pytest.raises(SystemExit) as error:

        pipeline.main([
            "--ingest",
            "--verify",
        ])

    assert error.value.code == 2


def test_verify_does_not_modify_artifacts(
    completed_pipeline,
):

    paths = completed_pipeline

    artifact_paths = [
        paths["dataset_path"],
        paths["database_path"],
        paths["report_path"],
        *paths["output_dir"].rglob("*.csv"),
    ]

    before = {
        path: (
            path.read_bytes(),
            path.stat().st_mtime_ns,
        )
        for path in artifact_paths
    }

    summary = execute_verification(paths)

    after = {
        path: (
            path.read_bytes(),
            path.stat().st_mtime_ns,
        )
        for path in artifact_paths
    }

    assert summary["total_customers"] == 3

    assert before == after


def test_verify_detects_modified_report(
    completed_pipeline,
):

    paths = completed_pipeline

    report = json.loads(
        paths["report_path"].read_text(
            encoding="utf-8"
        )
    )

    report["total_records"] = 999

    paths["report_path"].write_text(
        json.dumps(report),
        encoding="utf-8",
    )

    with pytest.raises(
        RuntimeError,
        match="quality report",
    ):

        execute_verification(paths)


def test_verify_detects_modified_csv(
    completed_pipeline,
):

    paths = completed_pipeline

    query_file = (
        paths["output_dir"] / "query_01.csv"
    )

    with query_file.open(
        "a",
        encoding="utf-8",
    ) as file:

        file.write("\n999\n")

    with pytest.raises(
        RuntimeError,
        match="SQL report mismatch",
    ):

        execute_verification(paths)


def test_verify_detects_modified_database(
    completed_pipeline,
):

    paths = completed_pipeline

    with closing(
        sqlite3.connect(paths["database_path"])
    ) as connection:

        with connection:

            connection.execute("""
                UPDATE customers_raw
                SET MonthlyCharges = '999.00'
                WHERE customerID = 'TEST-001'
            """)

    with pytest.raises(
        RuntimeError,
        match="Raw database contents differ",
    ):

        execute_verification(paths)


def test_verify_does_not_create_missing_database(
    completed_pipeline,
):

    paths = completed_pipeline

    paths["database_path"].unlink()

    with pytest.raises(FileNotFoundError):

        execute_verification(paths)

    assert not paths["database_path"].exists()


def test_supplemental_report_exports(
    completed_pipeline,
):

    paths = completed_pipeline

    files = {
        path.name
        for path in paths[
            "supplemental_output_dir"
        ].glob("*.csv")
    }

    assert files == {
        "supplemental_01.csv",
        "supplemental_02.csv",
        "supplemental_03.csv",
    }


def test_analyze_does_not_modify_database(
    completed_pipeline,
):

    paths = completed_pipeline

    database = paths["database_path"]

    before = (
        database.read_bytes(),
        database.stat().st_mtime_ns,
    )

    execute_analysis(paths)

    after = (
        database.read_bytes(),
        database.stat().st_mtime_ns,
    )

    assert before == after


def test_top_ten_churned_customers(tmp_path):

    records = [
        make_customer(
            customerID=f"TEST-{number:03d}",
            MonthlyCharges=str(number + 50),
            Churn="Yes",
        )
        for number in range(1, 13)
    ]

    records.append(
        make_customer(
            customerID="RETAINED-001",
            MonthlyCharges="999",
            Churn="No",
        )
    )

    dataframe = pd.DataFrame(
        records,
        dtype="string",
    )

    valid, _ = validate_dataframe(dataframe)

    database_path = tmp_path / "customers.db"

    initialize_database(
        database_path,
        SCHEMA_PATH,
    )

    ingest_raw_customers(
        database_path,
        valid,
    )

    output_dir = tmp_path / "sql"

    run_business_analysis(
        database_path,
        QUERIES_PATH,
        output_dir,
    )

    with (
        output_dir / "query_10.csv"
    ).open(
        encoding="utf-8",
        newline="",
    ) as file:

        rows = list(csv.DictReader(file))

    assert len(rows) == 10

    assert all(
        row["Churn"] == "Yes"
        for row in rows
    )

    charges = [
        float(row["MonthlyCharges"])
        for row in rows
    ]

    assert charges == sorted(
        charges,
        reverse=True,
    )

    assert charges[0] == 62.0

    assert charges[-1] == 53.0


def test_legacy_schema_is_rejected(tmp_path):

    database_path = tmp_path / "legacy.db"

    with closing(
        sqlite3.connect(database_path)
    ) as connection:

        connection.execute(
            "CREATE TABLE customers (customerID TEXT)"
        )

        connection.commit()

    with pytest.raises(
        RuntimeError,
        match="Legacy database schema",
    ):

        initialize_database(
            database_path,
            SCHEMA_PATH,
        )