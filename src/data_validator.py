"""Validate and clean customer churn records."""

import math
from collections import Counter

from src.data_loader import EXPECTED_COLUMNS


YES_NO = {"Yes", "No"}

INTERNET_SERVICE_OPTIONS = {
    "Yes",
    "No",
    "No internet service",
}

CATEGORICAL_COLUMNS = {
    "gender": {"Male", "Female"},
    "Partner": YES_NO,
    "Dependents": YES_NO,
    "PhoneService": YES_NO,
    "MultipleLines": {"Yes", "No", "No phone service"},
    "InternetService": {"DSL", "Fiber optic", "No"},
    "OnlineSecurity": INTERNET_SERVICE_OPTIONS,
    "OnlineBackup": INTERNET_SERVICE_OPTIONS,
    "DeviceProtection": INTERNET_SERVICE_OPTIONS,
    "TechSupport": INTERNET_SERVICE_OPTIONS,
    "StreamingTV": INTERNET_SERVICE_OPTIONS,
    "StreamingMovies": INTERNET_SERVICE_OPTIONS,
    "Contract": {
        "Month-to-month",
        "One year",
        "Two year",
    },
    "PaperlessBilling": YES_NO,
    "PaymentMethod": {
        "Electronic check",
        "Mailed check",
        "Bank transfer (automatic)",
        "Credit card (automatic)",
    },
    "Churn": YES_NO,
}


def is_missing(value) -> bool:
    """Check whether a value is missing or blank."""

    return value is None or str(value).strip() == ""


def count_missing_values(records: list[dict]) -> dict:
    """Count missing values in every available column."""

    columns = dict.fromkeys(
        column
        for record in records
        for column in record
    )

    missing_counts = {
        column: 0 for column in columns
    }

    for record in records:
        for column in columns:
            if is_missing(record.get(column)):
                missing_counts[column] += 1

    return missing_counts


def find_duplicate_ids(records: list[dict]) -> dict:
    """Identify customer IDs appearing multiple times."""

    customer_ids = [
        str(record["customerID"]).strip()
        for record in records
        if not is_missing(record.get("customerID"))
    ]

    counts = Counter(customer_ids)

    return {
        customer_id: count
        for customer_id, count in counts.items()
        if count > 1
    }


def parse_integer(value, column: str) -> int:
    """Convert an input into a non-negative integer."""

    if is_missing(value):
        raise ValueError(f"{column}: missing value")

    try:
        result = int(str(value).strip())
    except (TypeError, ValueError):
        raise ValueError(
            f"{column}: invalid integer"
        ) from None

    if result < 0:
        raise ValueError(
            f"{column}: negative value"
        )

    return result


def parse_float(value, column: str) -> float:
    """Convert an input into a finite non-negative float."""

    if is_missing(value):
        raise ValueError(f"{column}: missing value")

    try:
        result = float(str(value).strip())
    except (TypeError, ValueError):
        raise ValueError(
            f"{column}: invalid numeric value"
        ) from None

    if not math.isfinite(result):
        raise ValueError(
            f"{column}: non-finite numeric value"
        )

    if result < 0:
        raise ValueError(
            f"{column}: negative value"
        )

    return result


def validate_data(records: list[dict]) -> tuple[list[dict], dict]:
    """Validate records and generate a data quality report."""

    valid_records = []
    rejected_records = []
    seen_ids = set()

    issue_counts = Counter()
    nullable_total_charges = 0

    missing_counts = count_missing_values(records)
    duplicate_ids = find_duplicate_ids(records)

    for row_number, record in enumerate(records, start=2):

        cleaned = {}
        errors = []

        # Validate the required schema.
        if set(record) != set(EXPECTED_COLUMNS):
            errors.append("Invalid record schema")

        # Validate customer ID.
        customer_id = record.get("customerID")

        if is_missing(customer_id):
            errors.append("customerID: missing value")
        else:
            customer_id = str(customer_id).strip()
            cleaned["customerID"] = customer_id

            if customer_id in seen_ids:
                errors.append("customerID: duplicate ID")

        # Validate categorical columns.
        for column, allowed_values in CATEGORICAL_COLUMNS.items():

            value = record.get(column)

            if is_missing(value):
                errors.append(
                    f"{column}: missing value"
                )
                continue

            value = str(value).strip()

            if value not in allowed_values:
                errors.append(
                    f"{column}: invalid category"
                )
            else:
                cleaned[column] = value

        # Validate SeniorCitizen.
        try:
            senior_citizen = parse_integer(
                record.get("SeniorCitizen"),
                "SeniorCitizen",
            )

            if senior_citizen not in {0, 1}:
                errors.append(
                    "SeniorCitizen: expected 0 or 1"
                )
            else:
                cleaned["SeniorCitizen"] = senior_citizen

        except ValueError as exc:
            errors.append(str(exc))

        # Validate tenure.
        try:
            cleaned["tenure"] = parse_integer(
                record.get("tenure"),
                "tenure",
            )
        except ValueError as exc:
            errors.append(str(exc))

        # Validate MonthlyCharges.
        try:
            cleaned["MonthlyCharges"] = parse_float(
                record.get("MonthlyCharges"),
                "MonthlyCharges",
            )
        except ValueError as exc:
            errors.append(str(exc))

        # Validate TotalCharges.
        total_charges = record.get("TotalCharges")

        if is_missing(total_charges):

            if cleaned.get("tenure") == 0:
                cleaned["TotalCharges"] = None
            else:
                errors.append(
                    "TotalCharges: unexpected missing value"
                )

        else:
            try:
                cleaned["TotalCharges"] = parse_float(
                    total_charges,
                    "TotalCharges",
                )
            except ValueError as exc:
                errors.append(str(exc))

        # Reject records containing validation errors.
        if errors:

            issue_counts.update(errors)

            rejected_records.append({
                "csv_row": row_number,
                "customer_id": customer_id,
                "errors": errors,
            })

            continue

        # Track accepted records with nullable charges.
        if cleaned["TotalCharges"] is None:
            nullable_total_charges += 1

        # Preserve the original column order.
        valid_records.append({
            column: cleaned[column]
            for column in EXPECTED_COLUMNS
        })

        seen_ids.add(customer_id)

    total_records = len(records)

    report = {
        "total_records": total_records,
        "total_columns": len(EXPECTED_COLUMNS),
        "valid_records": len(valid_records),
        "rejected_records": len(rejected_records),
        "missing_values": missing_counts,
        "duplicate_customer_ids": duplicate_ids,
        "duplicate_id_count": len(duplicate_ids),
        "nullable_total_charges": nullable_total_charges,
        "validation_issues": dict(issue_counts),
        "rejected_record_details": rejected_records,
        "data_quality_score": round(
            len(valid_records) / total_records * 100,
            2,
        ) if total_records else 0.0,
        "raw_dataset_modified": False,
    }

    return valid_records, report