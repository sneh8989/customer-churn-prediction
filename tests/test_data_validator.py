"""Automated tests for customer data validation."""

import unittest
from copy import deepcopy

from src.data_loader import load_data

from src.data_validator import (
    count_missing_values,
    validate_data,
)

from tests.helpers import (
    DATASET_PATH,
    make_customer,
)


class TestDataValidator(unittest.TestCase):

    def test_valid_record(self):

        valid, report = validate_data([
            make_customer()
        ])

        self.assertEqual(len(valid), 1)
        self.assertEqual(report["rejected_records"], 0)
        self.assertEqual(valid[0]["tenure"], 12)
        self.assertEqual(valid[0]["MonthlyCharges"], 50.0)

    def test_missing_values(self):

        records = [
            {"name": "", "amount": "100"},
            {"name": "Sneh", "amount": " "},
            {"name": None, "amount": "200"},
        ]

        result = count_missing_values(records)

        self.assertEqual(result, {
            "name": 2,
            "amount": 1,
        })

    def test_duplicate_customer_ids(self):

        records = [
            make_customer(),
            make_customer(),
        ]

        valid, report = validate_data(records)

        self.assertEqual(len(valid), 1)
        self.assertEqual(report["rejected_records"], 1)
        self.assertEqual(report["duplicate_id_count"], 1)

    def test_invalid_category(self):

        valid, report = validate_data([
            make_customer(Churn="Unknown")
        ])

        self.assertEqual(len(valid), 0)
        self.assertEqual(report["rejected_records"], 1)

    def test_invalid_numeric_values(self):

        invalid_cases = [
            {"tenure": "-1"},
            {"MonthlyCharges": "not-a-number"},
            {"MonthlyCharges": "-50"},
            {"MonthlyCharges": "nan"},
            {"TotalCharges": "inf"},
            {"SeniorCitizen": "2"},
        ]

        for changes in invalid_cases:

            with self.subTest(changes=changes):

                valid, report = validate_data([
                    make_customer(**changes)
                ])

                self.assertEqual(len(valid), 0)
                self.assertEqual(
                    report["rejected_records"],
                    1,
                )

    def test_missing_customer_id(self):

        valid, report = validate_data([
            make_customer(customerID=" ")
        ])

        self.assertEqual(len(valid), 0)
        self.assertEqual(report["rejected_records"], 1)

    def test_missing_total_charges_zero_tenure(self):

        valid, report = validate_data([
            make_customer(
                tenure="0",
                TotalCharges=" ",
            )
        ])

        self.assertEqual(len(valid), 1)
        self.assertIsNone(valid[0]["TotalCharges"])
        self.assertEqual(
            report["nullable_total_charges"],
            1,
        )

    def test_missing_total_charges_existing_customer(self):

        valid, report = validate_data([
            make_customer(
                tenure="12",
                TotalCharges="",
            )
        ])

        self.assertEqual(len(valid), 0)
        self.assertEqual(report["rejected_records"], 1)

    def test_invalid_record_schema(self):

        record = make_customer()

        del record["Churn"]

        valid, report = validate_data([record])

        self.assertEqual(len(valid), 0)
        self.assertEqual(report["rejected_records"], 1)

    def test_input_records_are_not_modified(self):

        records = [make_customer()]

        original = deepcopy(records)

        validate_data(records)

        self.assertEqual(records, original)

    def test_actual_dataset_validation(self):

        records = load_data(DATASET_PATH)

        valid, report = validate_data(records)

        self.assertEqual(len(valid), 7043)
        self.assertEqual(report["rejected_records"], 0)
        self.assertEqual(report["duplicate_id_count"], 0)
        self.assertEqual(report["nullable_total_charges"], 11)


if __name__ == "__main__":
    unittest.main()