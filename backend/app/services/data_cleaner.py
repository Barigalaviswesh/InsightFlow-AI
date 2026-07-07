import pandas as pd


def clean_data(df: pd.DataFrame):
    """
    Cleans the uploaded dataset.
    """

    rows_before = len(df)

    # Remove duplicate rows
    duplicate_rows = int(df.duplicated().sum())
    df = df.drop_duplicates()

    # Fill missing numeric values
    numeric_columns = df.select_dtypes(include=["number"]).columns

    for column in numeric_columns:
        df[column] = df[column].fillna(df[column].mean())

    # Fill missing text values
    text_columns = df.select_dtypes(include=["object"]).columns

    for column in text_columns:
        df[column] = df[column].fillna("Unknown")
        df[column] = df[column].str.strip()

    rows_after = len(df)

    report = {
        "rows_before": rows_before,
        "rows_after": rows_after,
        "duplicates_removed": duplicate_rows,
        "missing_values_after_cleaning": int(df.isnull().sum().sum())
    }

    return df, report