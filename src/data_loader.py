"""Load and verify the raw customer churn dataset."""

import csv
import hashlib
from pathlib import Path

import pandas as pd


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

        return hashlib.file_digest(
            file,
            "sha256",
        ).hexdigest()


def verify_source_integrity(file_path: str | Path) -> str:
    """Verify that the original dataset is unchanged."""

    actual_hash = calculate_sha256(file_path)

    if actual_hash != EXPECTED_SHA256:

        raise ValueError(
            "Raw dataset integrity check failed."
        )

    return actual_hash


def validate_csv_structure(file_path: str | Path) -> int:
    """Verify CSV headers and row lengths before Pandas ingestion."""

    path = Path(file_path)

    if not path.is_file():

        raise FileNotFoundError(
            f"Dataset not found: {path}"
        )

    row_count = 0

    try:

        with path.open(
            "r",
            encoding="utf-8-sig",
            newline="",
        ) as file:

            reader = csv.reader(
                file,
                strict=True,
            )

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

                row_count += 1

    except csv.Error as exc:

        raise ValueError(
            f"Malformed CSV file: {exc}"
        ) from exc

    return row_count


def load_dataframe(
    file_path: str | Path,
) -> pd.DataFrame:
    """Load raw customer records into a Pandas DataFrame."""

    path = Path(file_path)

    expected_rows = validate_csv_structure(path)

    dataframe = pd.read_csv(
        path,
        encoding="utf-8-sig",
        dtype="string",
        keep_default_na=False,
        na_filter=False,
        skip_blank_lines=False,
        on_bad_lines="error",
    )

    if list(dataframe.columns) != list(EXPECTED_COLUMNS):

        raise ValueError(
            "Unexpected DataFrame schema."
        )

    if len(dataframe) != expected_rows:

        raise ValueError(
            "CSV and DataFrame row counts do not match."
        )

    return dataframe


def load_data(
    file_path: str | Path,
) -> list[dict[str, str]]:
    """Provide backward compatibility for existing consumers."""

    dataframe = load_dataframe(file_path)

    return dataframe.to_dict(
        orient="records"
    )