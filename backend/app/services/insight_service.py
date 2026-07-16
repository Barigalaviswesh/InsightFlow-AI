import pandas as pd


def generate_insights(df: pd.DataFrame):
    insights = []

    insights.append(f"Dataset contains {len(df)} records.")

    numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()

    for col in numeric_cols[:3]:  # top 3 numeric cols
        total = df[col].sum()
        avg = df[col].mean()
        insights.append(f"Total {col}: {total:,.2f}")
        insights.append(f"Average {col}: {avg:,.2f}")

    # try to find a categorical col paired with a numeric one for top-performer
    cat_cols = df.select_dtypes(include=["object"]).columns.tolist()
    if cat_cols and numeric_cols:
        cat = cat_cols[0]
        num = numeric_cols[0]
        try:
            top = df.groupby(cat)[num].sum().idxmax()
            insights.append(f"Top {cat} by {num}: {top}")
        except Exception:
            pass

    return insights
