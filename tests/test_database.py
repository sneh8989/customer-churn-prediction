"""Automated tests for SQLite database integration."""

import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from src.data_validator import validate_data

from src.database import (
    initialize_database,
    ingest_customers,
    get_database_summary,
)

from tests.helpers import (
    SCHEMA_PATH,
    make_customer,
)


class TestDatabase(unittest.TestCase):

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()

        self.db_path = (
            Path(self.temp_dir.name) / "test.db"
        )

        initialize_database(
            self.db_path,
            SCHEMA_PATH,
        )

        self.records, _ = validate_data([
            make_customer(
                customerID="TEST-001",
                Churn="Yes",
            ),
            make_customer(
                customerID="TEST-002",
                Churn="No",
            ),
        ])

    def tearDown(self):

        self.temp_dir.cleanup()

    def test_database_schema(self):

        with closing(
            sqlite3.connect(self.db_path)
        ) as connection:

            columns = connection.execute(
                "PRAGMA table_info(customers)"
            ).fetchall()

            integrity = connection.execute(
                "PRAGMA integrity_check"
            ).fetchone()[0]

        self.assertEqual(len(columns), 21)
        self.assertEqual(integrity, "ok")

    def test_database_ingestion(self):

        inserted = ingest_customers(
            self.db_path,
            self.records,
        )

        summary = get_database_summary(self.db_path)

        self.assertEqual(inserted, 2)
        self.assertEqual(summary["total_customers"], 2)
        self.assertEqual(summary["churned_customers"], 1)

    def test_repeatable_ingestion(self):

        ingest_customers(self.db_path, self.records)
        ingest_customers(self.db_path, self.records)

        summary = get_database_summary(self.db_path)

        self.assertEqual(summary["total_customers"], 2)
        self.assertEqual(summary["unique_customers"], 2)

    def test_snapshot_replacement(self):

        ingest_customers(self.db_path, self.records)

        ingest_customers(
            self.db_path,
            [self.records[0]],
        )

        summary = get_database_summary(self.db_path)

        self.assertEqual(summary["total_customers"], 1)

    def test_duplicate_transaction_rollback(self):

        ingest_customers(self.db_path, self.records)

        duplicate_records = [
            self.records[0],
            self.records[0],
        ]

        with self.assertRaises(sqlite3.IntegrityError):

            ingest_customers(
                self.db_path,
                duplicate_records,
            )

        summary = get_database_summary(self.db_path)

        self.assertEqual(summary["total_customers"], 2)

    def test_empty_ingestion_rejected(self):

        ingest_customers(self.db_path, self.records)

        with self.assertRaises(ValueError):
            ingest_customers(self.db_path, [])

        summary = get_database_summary(self.db_path)

        self.assertEqual(summary["total_customers"], 2)

    def test_nullable_total_charges(self):

        records, _ = validate_data([
            make_customer(
                tenure="0",
                TotalCharges="",
            )
        ])

        ingest_customers(self.db_path, records)

        summary = get_database_summary(self.db_path)

        self.assertEqual(
            summary["missing_total_charges"],
            1,
        )


if __name__ == "__main__":
    unittest.main()