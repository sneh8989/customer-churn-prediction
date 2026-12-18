import pandas as pd


def find_blank_values(df: pd.DataFrame) -> dict:
    result = {}

    for column in df.columns:
        blank_count = (
            df[column]
            .astype("string")
            .str.strip()
            .eq("")
            .sum()
        )

        result[column] = int(blank_count)

    return result