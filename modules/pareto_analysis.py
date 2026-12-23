
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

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

    print("Product profitability data loaded.")

    return df


# ==========================================
# 3. CALCULATE PARETO ANALYSIS
# ==========================================

def calculate_pareto(df):

    df = df.copy()

    df["Total_Gross_Profit"] = pd.to_numeric(
        df["Total_Gross_Profit"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["Product ID", "Product Name",
                "Total_Gross_Profit"]
    )

    if df["Product ID"].duplicated().any():
        raise ValueError(
            "Duplicate Product IDs found in input."
        )

    # Sort products by gross profit
    df = df.sort_values(
        "Total_Gross_Profit",
        ascending=False
    ).reset_index(drop=True)

    total_profit = df["Total_Gross_Profit"].sum()

    if total_profit <= 0:
        raise ValueError(
            "Total gross profit must be positive."
        )

    # Calculate profit contribution
    df["Profit_Contribution_Percent"] = (
        df["Total_Gross_Profit"]
        / total_profit
    ) * 100

    # Calculate cumulative profit
    df["Cumulative_Gross_Profit"] = (
        df["Total_Gross_Profit"].cumsum()
    )

    # Calculate cumulative contribution
    df["Cumulative_Profit_Percent"] = (
        df["Cumulative_Gross_Profit"]
        / total_profit
    ) * 100

    # Product ranking
    df["Pareto_Rank"] = range(1, len(df) + 1)

    # Identify products up to the 80% threshold
    df["Pareto_80_Percent_Group"] = (
        df["Cumulative_Profit_Percent"].shift(
            1, fill_value=0
        ) < 80
    )

    return df, total_profit


# ==========================================
# 4. GENERATE PARETO SUMMARY
# ==========================================

def create_summary(df, total_profit):

    selected = df[
        df["Pareto_80_Percent_Group"]
    ]

    summary = pd.DataFrame([{
        "Total_Products": len(df),
        "Total_Gross_Profit": total_profit,
        "Products_Contributing_To_80_Percent":
            len(selected),
        "Actual_Profit_Contribution_Percent":
            selected["Profit_Contribution_Percent"].sum(),
        "Product_Count_Percent":
            len(selected) / len(df) * 100,
        "Top_Product":
            df.iloc[0]["Product Name"],
        "Top_Product_Gross_Profit":
            df.iloc[0]["Total_Gross_Profit"]
    }])

    return summary



# ==========================================
# 5. CREATE PARETO CHART
# ==========================================

def create_pareto_chart(df):

    fig, ax1 = plt.subplots(figsize=(14, 7))

    x = range(len(df))

    # LEFT Y-AXIS: Gross Profit bars
    bars = ax1.bar(
        x,
        df["Total_Gross_Profit"],
        color="steelblue",
        label="Gross Profit"
    )

    ax1.set_xlabel("Products")
    ax1.set_ylabel("Gross Profit", color="steelblue")
    ax1.tick_params(axis="y", labelcolor="steelblue")

    # RIGHT Y-AXIS: Cumulative Profit Percentage
    ax2 = ax1.twinx()

    line, = ax2.plot(
        x,
        df["Cumulative_Profit_Percent"],
        marker="o",
        color="red",
        linewidth=2,
        label="Cumulative Profit %"
    )

    # 80% threshold line
    threshold = ax2.axhline(
        y=80,
        color="green",
        linestyle="--",
        linewidth=2,
        label="80% Profit Threshold"
    )

    ax2.set_ylabel("Cumulative Profit Percentage (%)")
    ax2.set_ylim(0, 110)

    # Product names
    ax1.set_xticks(list(x))
    ax1.set_xticklabels(
        df["Product Name"],
        rotation=60,
        ha="right"
    )

    # Chart title
    plt.title(
        "CandyProfit Analytics - Pareto Analysis"
    )

    # Combined legend
    ax1.legend(
        [bars, line, threshold],
        [
            "Gross Profit",
            "Cumulative Profit %",
            "80% Profit Threshold"
        ],
        loc="upper left"
    )

    ax1.grid(
        axis="y",
        alpha=0.3
    )

    plt.tight_layout()

    chart_file = OUTPUT_DIR / "pareto_chart.png"

    plt.savefig(
        chart_file,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print("Pareto chart saved:", chart_file)



# ==========================================
# 6. SAVE OUTPUT FILES
# ==========================================

def save_results(df, summary):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    detail_file = (
        OUTPUT_DIR / "product_pareto_analysis.csv"
    )

    summary_file = (
        OUTPUT_DIR / "pareto_summary.csv"
    )

    df.to_csv(detail_file, index=False)
    summary.to_csv(summary_file, index=False)

    print("\nPARETO OUTPUT FILES CREATED")

    print(detail_file)
    print(summary_file)


# ==========================================
# 7. MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    print("\n")
    print("=" * 55)
    print("       CANDYPROFIT ANALYTICS")
    print("             PARETO ANALYSIS")
    print("=" * 55)

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    data = load_data()

    pareto_data, total_profit = calculate_pareto(
        data
    )

    summary = create_summary(
        pareto_data,
        total_profit
    )

    save_results(
        pareto_data,
        summary
    )

    create_pareto_chart(pareto_data)

    print("\nPARETO ANALYSIS SUMMARY")

    print(summary.to_string(index=False))

    print("\nPRODUCT CONTRIBUTION")

    print(
        pareto_data[
            [
                "Pareto_Rank",
                "Product Name",
                "Total_Gross_Profit",
                "Profit_Contribution_Percent",
                "Cumulative_Profit_Percent",
                "Pareto_80_Percent_Group"
            ]
        ].to_string(index=False)
    )

    print("\nPareto analysis completed successfully.")
