import pandas as pd


def clean_data(df: pd.DataFrame):
    rows_before = len(df)

    # drop dupes first
    duplicate_rows = int(df.duplicated().sum())
    df = df.drop_duplicates()

    numeric_cols = df.select_dtypes(include=["number"]).columns
    for col in numeric_cols:
        df[col] = df[col].fillna(df[col].mean())

    text_cols = df.select_dtypes(include=["object"]).columns
    for col in text_cols:
        df[col] = df[col].fillna("Unknown")
        df[col] = df[col].str.strip()

    report = {
        "rows_before": rows_before,
        "rows_after": len(df),
        "duplicates_removed": duplicate_rows,
        "nulls_filled": int(df.isnull().sum().sum()),
    }

    return df, report
