"""Automated tests for SQL business analysis."""

import csv
import tempfile
import unittest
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
from src.business_analysis import (
    load_queries,
    run_business_analysis,
)

from tests.helpers import (
    SCHEMA_PATH,
    QUERIES_PATH,
    DATASET_PATH,
    make_customer,
)


class TestBusinessAnalysis(unittest.TestCase):

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()

        self.root = Path(self.temp_dir.name)

        self.db_path = self.root / "test.db"
        self.output_dir = self.root / "sql_outputs"

        initialize_database(
            self.db_path,
            SCHEMA_PATH,
        )

        records, _ = validate_data([
            make_customer(
                customerID="TEST-001",
                Churn="Yes",
            ),
            make_customer(
                customerID="TEST-002",
                Churn="No",
            ),
        ])

        ingest_customers(self.db_path, records)

    def tearDown(self):

        self.temp_dir.cleanup()

    def test_load_ten_queries(self):

        queries = load_queries(QUERIES_PATH)

        self.assertEqual(len(queries), 10)

        self.assertEqual(
            list(queries),
            [
                f"query_{number:02d}"
                for number in range(1, 11)
            ],
        )

    def test_invalid_query_file(self):

        invalid_path = self.root / "invalid.sql"

        invalid_path.write_text(
            "-- query_01\nSELECT 1;",
            encoding="utf-8",
        )

        with self.assertRaises(ValueError):
            load_queries(invalid_path)

    def test_query_execution_and_csv_exports(self):

        results = run_business_analysis(
            self.db_path,
            QUERIES_PATH,
            self.output_dir,
        )

        self.assertEqual(len(results), 10)

        for number in range(1, 11):

            path = (
                self.output_dir /
                f"query_{number:02d}.csv"
            )

            self.assertTrue(path.is_file())

            with path.open(
                encoding="utf-8",
                newline="",
            ) as file:

                rows = list(csv.reader(file))

            self.assertGreaterEqual(len(rows), 2)

    def test_correct_churn_rate(self):

        run_business_analysis(
            self.db_path,
            QUERIES_PATH,
            self.output_dir,
        )

        path = self.output_dir / "query_01.csv"

        with path.open(
            encoding="utf-8",
            newline="",
        ) as file:

            result = next(csv.DictReader(file))

        self.assertEqual(
            int(result["total_customers"]),
            2,
        )

        self.assertEqual(
            float(result["churn_rate_pct"]),
            50.0,
        )

    def test_reproducible_query_outputs(self):

        run_business_analysis(
            self.db_path,
            QUERIES_PATH,
            self.output_dir,
        )

        first_results = {
            path.name: path.read_bytes()
            for path in self.output_dir.glob("*.csv")
        }

        run_business_analysis(
            self.db_path,
            QUERIES_PATH,
            self.output_dir,
        )

        second_results = {
            path.name: path.read_bytes()
            for path in self.output_dir.glob("*.csv")
        }

        self.assertEqual(first_results, second_results)

    def test_actual_dataset_end_to_end(self):

        original_hash = verify_source_integrity(DATASET_PATH)

        records = load_data(DATASET_PATH)

        valid, report = validate_data(records)

        inserted = ingest_customers(
            self.db_path,
            valid,
        )

        summary = get_database_summary(self.db_path)

        results = run_business_analysis(
            self.db_path,
            QUERIES_PATH,
            self.output_dir,
        )

        self.assertEqual(inserted, 7043)
        self.assertEqual(summary["unique_customers"], 7043)
        self.assertEqual(summary["churned_customers"], 1869)
        self.assertEqual(summary["retained_customers"], 5174)
        self.assertEqual(report["nullable_total_charges"], 11)
        self.assertEqual(len(results), 10)

        with (
            self.output_dir / "query_01.csv"
        ).open(encoding="utf-8", newline="") as file:

            result = next(csv.DictReader(file))

        self.assertAlmostEqual(
            float(result["churn_rate_pct"]),
            26.54,
            places=2,
        )

        final_hash = verify_source_integrity(DATASET_PATH)

        self.assertEqual(original_hash, final_hash)


if __name__ == "__main__":
    unittest.main()