
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "Nassau Candy Distributor.csv"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# 2. LOAD ORIGINAL DATA
# ==========================================

def load_data():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {INPUT_FILE}"
        )

    df = pd.read_csv(INPUT_FILE)

    required_columns = [
        "Order ID",
        "Order Date",
        "Ship Date"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    return df


# ==========================================
# 3. PREPARE DATE INFORMATION
# ==========================================

def prepare_dates(df):

    df = df.copy()

    # Extract year from Order ID
    df["Order_ID_Year"] = pd.to_numeric(
        df["Order ID"].str.extract(
            r"^[A-Z]{2}-(\d{4})-"
        )[0],
        errors="coerce"
    )

    # Parse dates using the original DD-MM-YYYY format
    df["Order_Date_Parsed"] = pd.to_datetime(
        df["Order Date"],
        format="%d-%m-%Y",
        errors="coerce"
    )

    df["Ship_Date_Parsed"] = pd.to_datetime(
        df["Ship Date"],
        format="%d-%m-%Y",
        errors="coerce"
    )

    # Extract date years
    df["Order_Date_Year"] = (
        df["Order_Date_Parsed"].dt.year
    )

    df["Ship_Date_Year"] = (
        df["Ship_Date_Parsed"].dt.year
    )

    # Calculate shipping duration
    df["Shipping_Days"] = (
        df["Ship_Date_Parsed"] -
        df["Order_Date_Parsed"]
    ).dt.days

    # Identify year mismatches
    df["Order_ID_Year_Mismatch"] = (
        df["Order_ID_Year"] !=
        df["Order_Date_Year"]
    )

    # Identify ship dates earlier than order dates
    df["Negative_Shipping_Duration"] = (
        df["Shipping_Days"] < 0
    )

    # Flag unusually long durations for investigation.
    # This is a review flag, not proof of an error.
    df["Shipping_Duration_Review"] = (
        df["Shipping_Days"] > 30
    )

    return df


# ==========================================
# 4. CREATE DATE QUALITY SUMMARY
# ==========================================

def create_summary(df):

    total_records = len(df)

    valid_order_dates = (
        df["Order_Date_Parsed"].notna().sum()
    )

    valid_ship_dates = (
        df["Ship_Date_Parsed"].notna().sum()
    )

    valid_durations = (
        df["Shipping_Days"].notna().sum()
    )

    summary = [
        ["Total Records", total_records],

        [
            "Missing Order Dates",
            df["Order_Date_Parsed"].isna().sum()
        ],

        [
            "Missing Ship Dates",
            df["Ship_Date_Parsed"].isna().sum()
        ],

        ["Valid Order Dates", valid_order_dates],

        ["Valid Ship Dates", valid_ship_dates],

        ["Valid Shipping Durations", valid_durations],

        [
            "Order ID Year Mismatches",
            df["Order_ID_Year_Mismatch"].sum()
        ],

        [
            "Negative Shipping Durations",
            df["Negative_Shipping_Duration"].sum()
        ],

        [
            "Shipping Durations Above 30 Days",
            df["Shipping_Duration_Review"].sum()
        ],

        [
            "Minimum Shipping Days",
            df["Shipping_Days"].min()
        ],

        [
            "Maximum Shipping Days",
            df["Shipping_Days"].max()
        ],

        [
            "Average Shipping Days",
            df["Shipping_Days"].mean()
        ],

        [
            "Median Shipping Days",
            df["Shipping_Days"].median()
        ],

        [
            "Order Date Start",
            df["Order_Date_Parsed"].min()
        ],

        [
            "Order Date End",
            df["Order_Date_Parsed"].max()
        ],

        [
            "Ship Date Start",
            df["Ship_Date_Parsed"].min()
        ],

        [
            "Ship Date End",
            df["Ship_Date_Parsed"].max()
        ]
    ]

    summary_df = pd.DataFrame(
        summary,
        columns=["Metric", "Value"]
    )

    return summary_df


# ==========================================
# 5. CREATE YEAR DISTRIBUTIONS
# ==========================================

def create_year_analysis(df):

    order_id_years = (
        df["Order_ID_Year"]
        .value_counts()
        .sort_index()
    )

    order_date_years = (
        df["Order_Date_Year"]
        .value_counts()
        .sort_index()
    )

    ship_date_years = (
        df["Ship_Date_Year"]
        .value_counts()
        .sort_index()
    )

    year_analysis = pd.concat(
        [
            order_id_years.rename("Order_ID_Year"),
            order_date_years.rename("Order_Date_Year"),
            ship_date_years.rename("Ship_Date_Year")
        ],
        axis=1
    ).fillna(0).astype(int)

    return year_analysis


# ==========================================
# 6. CREATE DATE QUALITY CHART
# ==========================================

def create_chart(df):

    fig, axes = plt.subplots(
        3, 1,
        figsize=(12, 14)
    )

    # Chart 1: Order ID year distribution
    df["Order_ID_Year"].value_counts().sort_index().plot(
        kind="bar",
        ax=axes[0]
    )

    axes[0].set_title("Order ID Year Distribution")
    axes[0].set_xlabel("Year")
    axes[0].set_ylabel("Number of Records")
    axes[0].tick_params(axis="x", rotation=0)

    # Chart 2: Ship Date year distribution
    df["Ship_Date_Year"].value_counts().sort_index().plot(
        kind="bar",
        ax=axes[1]
    )

    axes[1].set_title("Ship Date Year Distribution")
    axes[1].set_xlabel("Year")
    axes[1].set_ylabel("Number of Records")
    axes[1].tick_params(axis="x", rotation=0)

    # Chart 3: Shipping duration distribution
    df["Shipping_Days"].dropna().plot(
        kind="hist",
        bins=20,
        ax=axes[2]
    )

    axes[2].set_title("Shipping Duration Distribution")
    axes[2].set_xlabel("Shipping Days")
    axes[2].set_ylabel("Number of Records")

    plt.tight_layout()

    chart_path = (
        OUTPUT_DIR / "date_quality_chart.png"
    )

    plt.savefig(
        chart_path,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print("Chart created:", chart_path)


# ==========================================
# 7. SAVE OUTPUT FILES
# ==========================================

def save_outputs(df, summary, year_analysis):

    # Detailed record-level date report
    detail_columns = [
        "Order ID",
        "Order Date",
        "Ship Date",
        "Order_ID_Year",
        "Order_Date_Year",
        "Ship_Date_Year",
        "Shipping_Days",
        "Order_ID_Year_Mismatch",
        "Negative_Shipping_Duration",
        "Shipping_Duration_Review"
    ]

    details = df[detail_columns].copy()

    details.to_csv(
        OUTPUT_DIR / "date_quality_details.csv",
        index=False
    )

    summary.to_csv(
        OUTPUT_DIR / "date_quality_summary.csv",
        index=False
    )

    year_analysis.to_csv(
        OUTPUT_DIR / "date_year_analysis.csv"
    )

    print("\nDATE QUALITY OUTPUT FILES CREATED")

    print("date_quality_details.csv")
    print("date_quality_summary.csv")
    print("date_year_analysis.csv")
    print("date_quality_chart.png")


# ==========================================
# 8. MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    print("=" * 55)
    print("       CANDYPROFIT ANALYTICS")
    print("       DATE QUALITY ANALYSIS")
    print("=" * 55)

    original_data = load_data()

    prepared_data = prepare_dates(original_data)

    summary = create_summary(prepared_data)

    year_analysis = create_year_analysis(
        prepared_data
    )

    save_outputs(
        prepared_data,
        summary,
        year_analysis
    )

    create_chart(prepared_data)

    print("\nDATE QUALITY SUMMARY")

    print(
        summary.to_string(index=False)
    )

    print("\nYEAR DISTRIBUTION")

    print(
        year_analysis.to_string()
    )

    print("\nDate quality analysis completed.")
