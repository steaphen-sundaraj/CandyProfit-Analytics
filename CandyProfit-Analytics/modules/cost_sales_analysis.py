
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# ==========================================
# 1. PROJECT PATHS
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    PROJECT_ROOT
    / "outputs"
    / "product_profitability.csv"
)

OUTPUT_DIR = PROJECT_ROOT / "outputs"


# ==========================================
# 2. LOAD PRODUCT PROFITABILITY DATA
# ==========================================

def load_data():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"File not found: {INPUT_FILE}"
        )

    df = pd.read_csv(INPUT_FILE)

    required_columns = [
        "Product ID",
        "Product Name",
        "Division",
        "Total_Sales",
        "Total_Cost",
        "Total_Gross_Profit"
    ]

    missing = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing columns: {missing}"
        )

    numeric_columns = [
        "Total_Sales",
        "Total_Cost",
        "Total_Gross_Profit"
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    df = df.dropna(
        subset=required_columns
    ).copy()

    # Exclude invalid financial records
    df = df[
        (df["Total_Sales"] > 0)
        & (df["Total_Cost"] >= 0)
        & (df["Total_Gross_Profit"] >= 0)
    ].copy()

    if df.empty:
        raise ValueError(
            "No valid product records found."
        )

    if df["Product ID"].duplicated().any():
        raise ValueError(
            "Duplicate Product IDs found."
        )

    print("Product profitability data loaded.")

    return df


# ==========================================
# 3. CALCULATE COST AND MARGIN METRICS
# ==========================================

def calculate_cost_metrics(df):

    df = df.copy()

    # Cost as a percentage of sales
    df["Cost_to_Sales_Percent"] = (
        df["Total_Cost"]
        / df["Total_Sales"]
    ) * 100

    # Calculate gross margin
    df["Gross_Margin_Percent"] = (
        df["Total_Gross_Profit"]
        / df["Total_Sales"]
    ) * 100

    # Portfolio median benchmarks
    median_sales = df["Total_Sales"].median()

    median_margin = (
        df["Gross_Margin_Percent"].median()
    )

    median_cost_ratio = (
        df["Cost_to_Sales_Percent"].median()
    )

    # Identify cost-heavy products
    df["Cost_Heavy_Flag"] = (
        df["Cost_to_Sales_Percent"]
        > median_cost_ratio
    )

    # Identify products with below-median margins
    df["Margin_Risk_Flag"] = (
        df["Gross_Margin_Percent"]
        < median_margin
    )

    # Identify high-sales, low-margin products
    df["High_Sales_Low_Margin_Flag"] = (
        (df["Total_Sales"] >= median_sales)
        & (df["Gross_Margin_Percent"] < median_margin)
    )

    # Product diagnostic categories
    conditions = [
        (
            (df["Total_Sales"] >= median_sales)
            & (df["Gross_Margin_Percent"] >= median_margin)
        ),
        (
            (df["Total_Sales"] >= median_sales)
            & (df["Gross_Margin_Percent"] < median_margin)
        ),
        (
            (df["Total_Sales"] < median_sales)
            & (df["Gross_Margin_Percent"] >= median_margin)
        )
    ]

    choices = [
        "High Sales / Higher Margin",
        "High Sales / Lower Margin",
        "Lower Sales / Higher Margin"
    ]

    df["Diagnostic_Category"] = np.select(
        conditions,
        choices,
        default="Lower Sales / Lower Margin"
    )

    # Suggested review areas, not automatic decisions
    df["Recommended_Review"] = np.select(
        [
            df["High_Sales_Low_Margin_Flag"],
            (
                df["Cost_Heavy_Flag"]
                & df["Margin_Risk_Flag"]
            ),
            (
                (df["Total_Sales"] < median_sales)
                & (df["Gross_Margin_Percent"] < median_margin)
            )
        ],
        [
            "Review pricing and product costs",
            "Review manufacturing and sourcing costs",
            "Review product viability and demand"
        ],
        default="Monitor product performance"
    )

    benchmarks = {
        "Median_Sales": median_sales,
        "Median_Gross_Margin_Percent": median_margin,
        "Median_Cost_to_Sales_Percent": median_cost_ratio
    }

    return df, benchmarks


# ==========================================
# 4. GENERATE COST ANALYSIS SUMMARY
# ==========================================

def create_summary(df, benchmarks):

    summary = pd.DataFrame([{
        "Total_Products": len(df),
        "Total_Sales": df["Total_Sales"].sum(),
        "Total_Cost": df["Total_Cost"].sum(),
        "Total_Gross_Profit": df["Total_Gross_Profit"].sum(),
        "Average_Gross_Margin_Percent":
            df["Gross_Margin_Percent"].mean(),
        "Cost_Heavy_Products":
            int(df["Cost_Heavy_Flag"].sum()),
        "Margin_Risk_Products":
            int(df["Margin_Risk_Flag"].sum()),
        "High_Sales_Low_Margin_Products":
            int(df["High_Sales_Low_Margin_Flag"].sum()),
        "Median_Sales": benchmarks["Median_Sales"],
        "Median_Gross_Margin_Percent":
            benchmarks["Median_Gross_Margin_Percent"],
        "Median_Cost_to_Sales_Percent":
            benchmarks["Median_Cost_to_Sales_Percent"]
    }])

    return summary




# ==========================================
# 5. CREATE PROFESSIONAL COST VS SALES CHART
# ==========================================

def create_scatter_chart(df, benchmarks):

    # Sort products by sales, highest first
    plot_df = df.sort_values(
        "Total_Sales",
        ascending=False
    ).reset_index(drop=True).copy()

    plot_df["Chart_ID"] = range(
        1, len(plot_df) + 1
    )

    fig, ax = plt.subplots(figsize=(17, 9))

    # Scatter plot
    ax.scatter(
        plot_df["Total_Cost"],
        plot_df["Total_Sales"],
        s=120,
        color="steelblue",
        edgecolor="black",
        alpha=0.85,
        zorder=3
    )

    # Label positions around each point
    offsets = [
        (10, 12),
        (-15, 15),
        (10, -18),
        (-15, -18),
        (12, 25),
        (12, 10),
        (-15, 25),
        (12, -25),
        (-15, 10),
        (12, 25),
        (-15, -25),
        (12, 10),
        (-15, 20),
        (12, -15),
        (-15, 25)
    ]

    # Numbered labels instead of long product names
    for i, row in plot_df.iterrows():

        ax.annotate(
            str(row["Chart_ID"]),
            (
                row["Total_Cost"],
                row["Total_Sales"]
            ),
            xytext=offsets[i],
            textcoords="offset points",
            fontsize=9,
            fontweight="bold",
            bbox=dict(
                boxstyle="circle,pad=0.25",
                facecolor="white",
                edgecolor="gray"
            ),
            arrowprops=dict(
                arrowstyle="-",
                color="gray",
                alpha=0.6
            )
        )

    # Median sales line
    ax.axhline(
        y=benchmarks["Median_Sales"],
        color="green",
        linestyle="--",
        linewidth=1.5,
        label="Median Sales"
    )

    # Median cost line
    median_cost = plot_df["Total_Cost"].median()

    ax.axvline(
        x=median_cost,
        color="red",
        linestyle="--",
        linewidth=1.5,
        label="Median Cost"
    )

    ax.set_xlabel(
        "Total Cost",
        fontsize=11
    )

    ax.set_ylabel(
        "Total Sales",
        fontsize=11
    )

    ax.set_title(
        "CandyProfit Analytics - Cost vs Sales Analysis",
        fontsize=14
    )

    ax.legend(loc="upper left")
    ax.grid(alpha=0.25)

    # Product reference list on the right
    product_list = "\n".join(
        f'{int(row.Chart_ID)}. {row["Product Name"]}'
        for _, row in plot_df.iterrows()
    )

    fig.text(
        0.72,
        0.50,
        "PRODUCT REFERENCE\n\n" + product_list,
        fontsize=8.5,
        va="center",
        ha="left",
        linespacing=1.5
    )

    # Reserve space for product reference
    plt.tight_layout(
        rect=[0, 0, 0.70, 1]
    )

    chart_file = (
        OUTPUT_DIR / "cost_sales_scatter.png"
    )

    plt.savefig(
        chart_file,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print(
        "Professional scatter chart saved:",
        chart_file
    )



# ==========================================
# 6. SAVE OUTPUT FILES
# ==========================================

def save_results(df, summary):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    detail_file = (
        OUTPUT_DIR / "cost_sales_analysis.csv"
    )

    summary_file = (
        OUTPUT_DIR / "cost_sales_summary.csv"
    )

    df.to_csv(
        detail_file,
        index=False
    )

    summary.to_csv(
        summary_file,
        index=False
    )

    print("\nCOST ANALYSIS OUTPUT FILES CREATED")

    print(detail_file)
    print(summary_file)


# ==========================================
# 7. MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    print("\n")
    print("=" * 55)
    print("       CANDYPROFIT ANALYTICS")
    print("         COST STRUCTURE DIAGNOSTICS")
    print("=" * 55)

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    data = load_data()

    analysis_data, benchmarks = (
        calculate_cost_metrics(data)
    )

    summary = create_summary(
        analysis_data,
        benchmarks
    )

    save_results(
        analysis_data,
        summary
    )

    create_scatter_chart(
        analysis_data,
        benchmarks
    )

    print("\nCOST ANALYSIS SUMMARY")

    print(summary.to_string(index=False))

    print("\nPRODUCT DIAGNOSTICS")

    print(
        analysis_data[
            [
                "Product Name",
                "Total_Sales",
                "Total_Cost",
                "Total_Gross_Profit",
                "Gross_Margin_Percent",
                "Cost_to_Sales_Percent",
                "Diagnostic_Category",
                "Recommended_Review"
            ]
        ].to_string(index=False)
    )

    print(
        "\nCost structure diagnostics completed successfully."
    )
