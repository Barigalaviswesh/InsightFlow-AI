import os
import matplotlib.pyplot as plt


def generate_charts(df):

    chart_folder = "backend/app/static/charts"

    os.makedirs(chart_folder, exist_ok=True)

    charts = []

    # ----------------------------
    # BAR CHART
    # ----------------------------
    if "Product" in df.columns and "Sales" in df.columns:

        plt.figure(figsize=(8, 5))
        plt.bar(df["Product"], df["Sales"])
        plt.title("Sales by Product")
        plt.xticks(rotation=45)

        path = os.path.join(chart_folder, "bar_chart.png")

        plt.tight_layout()
        plt.savefig(path)
        plt.close()

        charts.append("/static/charts/bar_chart.png")

    # ----------------------------
    # LINE CHART
    # ----------------------------
    if "Date" in df.columns and "Sales" in df.columns:

        plt.figure(figsize=(8, 5))
        plt.plot(df["Date"], df["Sales"], marker="o")

        plt.title("Sales Trend")
        plt.xticks(rotation=45)

        path = os.path.join(chart_folder, "line_chart.png")

        plt.tight_layout()
        plt.savefig(path)
        plt.close()

        charts.append("/static/charts/line_chart.png")

    # ----------------------------
    # PIE CHART
    # ----------------------------
    if "Region" in df.columns and "Sales" in df.columns:

        region_sales = df.groupby("Region")["Sales"].sum()

        plt.figure(figsize=(6, 6))
        plt.pie(
            region_sales,
            labels=region_sales.index,
            autopct="%1.1f%%"
        )

        plt.title("Sales by Region")

        path = os.path.join(chart_folder, "pie_chart.png")

        plt.savefig(path)
        plt.close()

        charts.append("/static/charts/pie_chart.png")

    # ----------------------------
    # HISTOGRAM
    # ----------------------------
    if "Profit" in df.columns:

        plt.figure(figsize=(8, 5))
        plt.hist(df["Profit"], bins=5)

        plt.title("Profit Distribution")

        path = os.path.join(chart_folder, "histogram.png")

        plt.savefig(path)
        plt.close()

        charts.append("/static/charts/histogram.png")

    return charts