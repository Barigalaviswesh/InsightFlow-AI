import pandas as pd


def generate_insights(df: pd.DataFrame):

    insights = []

    # Dataset size
    insights.append(f"Dataset contains {len(df)} records.")

    # Sales insight
    if "Sales" in df.columns:
        insights.append(
            f"Total Sales: {df['Sales'].sum():,.2f}"
        )

        insights.append(
            f"Average Sales: {df['Sales'].mean():,.2f}"
        )

    # Profit insight
    if "Profit" in df.columns:
        insights.append(
            f"Total Profit: {df['Profit'].sum():,.2f}"
        )

    # Top Product
    if "Product" in df.columns and "Sales" in df.columns:
        top_product = (
            df.groupby("Product")["Sales"]
            .sum()
            .idxmax()
        )

        insights.append(
            f"Top Selling Product: {top_product}"
        )

    # Best Region
    if "Region" in df.columns and "Sales" in df.columns:
        best_region = (
            df.groupby("Region")["Sales"]
            .sum()
            .idxmax()
        )

        insights.append(
            f"Best Performing Region: {best_region}"
        )

    return insights