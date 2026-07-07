import pandas as pd


def read_file(file_path: str):
    """
    Reads CSV or Excel files and returns a Pandas DataFrame.
    """

    if file_path.endswith(".csv"):
        df = pd.read_csv(file_path)

    elif file_path.endswith(".xlsx"):
        df = pd.read_excel(file_path)

    else:
        raise ValueError("Unsupported file format")

    return df