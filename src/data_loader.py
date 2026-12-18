"""Load and verify the raw customer churn dataset."""

import csv
import hashlib
from pathlib import Path


EXPECTED_SHA256 = (
    "16320c9c1ec72448db59aa0a26a0b95401046"
    "bef5d02fd3aeb906448e3055e91"
)

EXPECTED_COLUMNS = (
    "customerID",
    "gender",
    "SeniorCitizen",
    "Partner",
    "Dependents",
    "tenure",
    "PhoneService",
    "MultipleLines",
    "InternetService",
    "OnlineSecurity",
    "OnlineBackup",
    "DeviceProtection",
    "TechSupport",
    "StreamingTV",
    "StreamingMovies",
    "Contract",
    "PaperlessBilling",
    "PaymentMethod",
    "MonthlyCharges",
    "TotalCharges",
    "Churn",
)


def calculate_sha256(file_path: str | Path) -> str:
    """Return the SHA-256 checksum of a file."""
    path = Path(file_path)

    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def verify_source_integrity(file_path: str | Path) -> str:
    """Verify that the original dataset has not been modified."""
    actual_hash = calculate_sha256(file_path)

    if actual_hash != EXPECTED_SHA256:
        raise ValueError(
            "Raw dataset integrity check failed."
        )

    return actual_hash


def load_data(file_path: str | Path) -> list[dict[str, str]]:
    """Load customer records without modifying the raw CSV."""
    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(
            f"Dataset not found: {path}"
        )

    records = []

    with path.open(
        "r",
        encoding="utf-8-sig",
        newline="",
    ) as file:

        reader = csv.reader(file, strict=True)
        header = next(reader, None)

        if header != list(EXPECTED_COLUMNS):
            raise ValueError(
                "Dataset schema does not match expected columns."
            )

        for row in reader:
            if len(row) != len(EXPECTED_COLUMNS):
                raise ValueError(
                    f"Invalid column count at line {reader.line_num}"
                )

            records.append(
                dict(zip(EXPECTED_COLUMNS, row))
            )

    return records