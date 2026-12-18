"""Automated tests for CSV loading and source integrity."""

import tempfile
import unittest
from pathlib import Path

from src.data_loader import (
    EXPECTED_SHA256,
    load_data,
    verify_source_integrity,
)

from tests.helpers import (
    DATASET_PATH,
    make_customer,
    write_test_csv,
)


class TestDataLoader(unittest.TestCase):

    def test_load_valid_csv(self):

        with tempfile.TemporaryDirectory() as directory:

            path = Path(directory) / "valid.csv"

            write_test_csv(path, [make_customer()])

            records = load_data(path)

            self.assertEqual(len(records), 1)
            self.assertEqual(len(records[0]), 21)
            self.assertEqual(
                records[0]["customerID"],
                "TEST-001",
            )

    def test_missing_csv(self):

        with tempfile.TemporaryDirectory() as directory:

            path = Path(directory) / "missing.csv"

            with self.assertRaises(FileNotFoundError):
                load_data(path)

    def test_invalid_schema(self):

        with tempfile.TemporaryDirectory() as directory:

            path = Path(directory) / "invalid.csv"

            path.write_text(
                "customerID,Churn\nTEST-001,Yes\n",
                encoding="utf-8",
            )

            with self.assertRaises(ValueError):
                load_data(path)

    def test_invalid_column_count(self):

        with tempfile.TemporaryDirectory() as directory:

            path = Path(directory) / "invalid_row.csv"

            write_test_csv(path, [make_customer()])

            with path.open(
                "a",
                encoding="utf-8",
            ) as file:
                file.write("incomplete-row\n")

            with self.assertRaises(ValueError):
                load_data(path)

    def test_modified_file_integrity_failure(self):

        with tempfile.TemporaryDirectory() as directory:

            path = Path(directory) / "modified.csv"

            path.write_text(
                "modified content",
                encoding="utf-8",
            )

            with self.assertRaises(ValueError):
                verify_source_integrity(path)

    def test_actual_dataset_integrity(self):

        actual_hash = verify_source_integrity(
            DATASET_PATH
        )

        records = load_data(DATASET_PATH)

        self.assertEqual(actual_hash, EXPECTED_SHA256)
        self.assertEqual(len(records), 7043)
        self.assertEqual(len(records[0]), 21)


if __name__ == "__main__":
    unittest.main()