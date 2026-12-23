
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
    / "analysis_ready_nassau_data.csv"
)

OUTPUT_DIR = PROJECT_ROOT / "outputs"


# ==========================================
# 2. LOAD DATASET
# ==========================================

def load_dataset():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {INPUT_FILE}"
        )

    df = pd.read_csv(INPUT_FILE)

    required_columns = [
        "Country/Region",
        "State/Province",
        "City",
        "Postal Code",
        "Region",
        "Order ID",
        "Customer ID",
        "Sales",
        "Gross Profit",
        "Cost",
        "Units"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    print("Geographic dataset loaded successfully.")

    return df


# ==========================================
# 3. PREPARE DATA
# ==========================================

def prepare_data(df):

    df = df.copy()

    # Convert financial columns to numeric
    numeric_columns = [
        "Sales",
        "Gross Profit",
        "Cost",
        "Units"
    ]

    for col in numeric_columns:

        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    # Clean location labels
    location_columns = [
        "Country/Region",
        "State/Province",
        "City",
        "Region"
    ]

    for col in location_columns:

        df[col] = (
            df[col]
            .astype("string")
            .str.strip()
        )

        df[col] = df[col].replace(
            "",
            pd.NA
        )

    # Remove records with missing required values
    df = df.dropna(
        subset=[
            "Country/Region",
            "State/Province",
            "City",
            "Region",
            "Sales",
            "Gross Profit",
            "Cost",
            "Units",
            "Order ID",
            "Customer ID"
        ]
    )

    # Keep financially valid records
    df = df[
        (df["Sales"] > 0)
        & (df["Units"] > 0)
        & (df["Cost"] >= 0)
    ].copy()

    return df


# ==========================================
# 4. CALCULATE GEOGRAPHIC METRICS
# ==========================================

def add_geographic_metrics(
    data,
    total_sales,
    total_profit
):

    data = data.copy()

    # Gross margin percentage
    data["Gross_Margin_Percent"] = (
        data["Total_Gross_Profit"]
        / data["Total_Sales"]
    ) * 100

    # Revenue contribution percentage
    data["Revenue_Contribution_Percent"] = (
        data["Total_Sales"]
        / total_sales
    ) * 100

    # Profit contribution percentage
    if total_profit != 0:

        data["Profit_Contribution_Percent"] = (
            data["Total_Gross_Profit"]
            / total_profit
        ) * 100

    else:

        data["Profit_Contribution_Percent"] = 0

    # Cost to sales percentage
    data["Cost_to_Sales_Percent"] = (
        data["Total_Cost"]
        / data["Total_Sales"]
    ) * 100

    return data


# ==========================================
# 5. STATE / PROVINCE-LEVEL ANALYSIS
# ==========================================

def analyze_states(
    df,
    total_sales,
    total_profit
):

    state = (
        df.groupby(
            [
                "Country/Region",
                "State/Province"
            ],
            as_index=False
        )
        .agg(
            Total_Sales=("Sales", "sum"),
            Total_Units=("Units", "sum"),
            Total_Cost=("Cost", "sum"),
            Total_Gross_Profit=("Gross Profit", "sum"),
            Total_Orders=("Order ID", "nunique"),
            Total_Customers=("Customer ID", "nunique")
        )
    )

    # Sort by sales
    state = state.sort_values(
        "Total_Sales",
        ascending=False
    )

    # Calculate geographic metrics
    state = add_geographic_metrics(
        state,
        total_sales,
        total_profit
    )

    # Sales ranking
    state["Sales_Rank"] = (
        state["Total_Sales"]
        .rank(
            method="min",
            ascending=False
        )
        .astype(int)
    )

    # Profit ranking
    state["Profit_Rank"] = (
        state["Total_Gross_Profit"]
        .rank(
            method="min",
            ascending=False
        )
        .astype(int)
    )

    # Cumulative sales contribution
    state["Cumulative_Sales_Percent"] = (
        state["Revenue_Contribution_Percent"].cumsum()
    )

    return state


# ==========================================
# 6. REGION-LEVEL ANALYSIS
# ==========================================

def analyze_regions(df, total_sales, total_profit):

    region = (
        df.groupby(
            ["Country/Region", "Region"],
            as_index=False
        )
        .agg(
            Total_Sales=("Sales", "sum"),
            Total_Units=("Units", "sum"),
            Total_Cost=("Cost", "sum"),
            Total_Gross_Profit=("Gross Profit", "sum"),
            Total_Orders=("Order ID", "nunique"),
            Total_Customers=("Customer ID", "nunique")
        )
    )

    region = region.sort_values(
        "Total_Sales",
        ascending=False
    ).reset_index(drop=True)

    region = add_geographic_metrics(
        region,
        total_sales,
        total_profit
    )

    return region


# ==========================================
# 7. CITY-LEVEL ANALYSIS
# ==========================================

def analyze_cities(
    df,
    total_sales,
    total_profit
):

    city = (
        df.groupby(
            [
                "Country/Region",
                "State/Province",
                "City"
            ],
            as_index=False
        )
        .agg(
            Total_Sales=("Sales", "sum"),
            Total_Units=("Units", "sum"),
            Total_Cost=("Cost", "sum"),
            Total_Gross_Profit=("Gross Profit", "sum"),
            Total_Orders=("Order ID", "nunique"),
            Total_Customers=("Customer ID", "nunique")
        )
    )

    city = city.sort_values(
        "Total_Sales",
        ascending=False
    )

    city = add_geographic_metrics(
        city,
        total_sales,
        total_profit
    )

    return city


# ==========================================
# 8. GEOGRAPHIC CONCENTRATION SUMMARY
# ==========================================

def calculate_geographic_summary(
    df,
    state,
    region,
    city,
    total_sales,
    total_profit
):

    # --------------------------------------
    # STATE / PROVINCE CONCENTRATION
    # --------------------------------------

    state_shares = (
        state["Revenue_Contribution_Percent"]
    )

    profit_shares = (
        state["Profit_Contribution_Percent"]
    )

    top_state = state.iloc[0]

    top_3_state_sales = (
        state_shares.head(3).sum()
    )

    top_5_state_sales = (
        state_shares.head(5).sum()
    )

    top_3_state_profit = (
        profit_shares.head(3).sum()
    )

    top_5_state_profit = (
        profit_shares.head(5).sum()
    )

    # Herfindahl-Hirschman Index
    state_hhi = (
        state_shares ** 2
    ).sum()

    # --------------------------------------
    # REGION CONCENTRATION
    # --------------------------------------

    top_region = region.iloc[0]

    # --------------------------------------
    # CITY CONCENTRATION
    # --------------------------------------

    top_city = city.iloc[0]

    top_5_city_sales = (
        city["Revenue_Contribution_Percent"]
        .head(5)
        .sum()
    )

    # --------------------------------------
    # CREATE SUMMARY TABLE
    # --------------------------------------

    summary = pd.DataFrame({

        "Metric": [

            "Total Sales",
            "Total Gross Profit",

            "Number of State/Province Jurisdictions",
            "Number of Countries",
            "Number of Regions",
            "Number of Cities",

            "Top Sales State/Province",
            "Top State/Province Sales",
            "Top State/Province Sales Contribution Percent",

            "Top 3 State/Province Sales Contribution Percent",
            "Top 5 State/Province Sales Contribution Percent",

            "Top 3 State/Province Profit Contribution Percent",
            "Top 5 State/Province Profit Contribution Percent",

            "State/Province Revenue HHI",

            "Top Sales Region",
            "Top Region Sales Contribution Percent",

            "Top Sales City",
            "Top 5 Cities Sales Contribution Percent"
        ],

        "Value": [

            total_sales,
            total_profit,

            len(state),
            df["Country/Region"].nunique(),
            len(region),
            len(city),

            top_state["State/Province"],
            top_state["Total_Sales"],
            top_state["Revenue_Contribution_Percent"],

            top_3_state_sales,
            top_5_state_sales,

            top_3_state_profit,
            top_5_state_profit,

            state_hhi,

            top_region["Region"],
            top_region["Revenue_Contribution_Percent"],

            top_city["City"],
            top_5_city_sales
        ]

    })

    return summary


# ==========================================
# 9. CREATE GEOGRAPHIC CHART
# ==========================================

def create_geographic_chart(
    state,
    region
):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    fig, axes = plt.subplots(
        1,
        2,
        figsize=(16, 7)
    )

    # --------------------------------------
    # TOP 10 STATES / PROVINCES BY SALES
    # --------------------------------------

    top_states = (
        state.head(10)
        .sort_values("Total_Sales")
    )

    state_labels = (
        top_states["State/Province"]
        + " ("
        + top_states["Country/Region"]
        + ")"
    )

    axes[0].barh(
        state_labels,
        top_states["Total_Sales"],
        label="Sales"
    )

    axes[0].set_title(
        "Top 10 States / Provinces by Sales"
    )

    axes[0].set_xlabel(
        "Total Sales"
    )

    axes[0].set_ylabel(
        "State / Province"
    )

    # --------------------------------------
    # REGIONAL SALES
    # --------------------------------------

    region_sorted = (
        region.sort_values("Total_Sales")
    )

    axes[1].barh(
        region_sorted["Region"],
        region_sorted["Total_Sales"],
        label="Sales"
    )

    axes[1].set_title(
        "Sales by Region"
    )

    axes[1].set_xlabel(
        "Total Sales"
    )

    axes[1].set_ylabel(
        "Region"
    )

    fig.suptitle(
        "CandyProfit Analytics - Geographic Analysis",
        fontsize=15
    )

    plt.tight_layout()

    chart_file = (
        OUTPUT_DIR
        / "geographic_concentration_chart.png"
    )

    plt.savefig(
        chart_file,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print("\nGeographic chart created:")
    print(chart_file)


# ==========================================
# 10. SAVE OUTPUT FILES
# ==========================================

def save_results(
    state,
    region,
    city,
    summary
):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # State / province analysis
    state.to_csv(
        OUTPUT_DIR / "geographic_state_analysis.csv",
        index=False
    )

    # Region analysis
    region.to_csv(
        OUTPUT_DIR / "geographic_region_analysis.csv",
        index=False
    )

    # City analysis
    city.to_csv(
        OUTPUT_DIR / "geographic_city_analysis.csv",
        index=False
    )

    # Geographic summary
    summary.to_csv(
        OUTPUT_DIR / "geographic_summary.csv",
        index=False
    )

    print("\nGEOGRAPHIC ANALYSIS FILES CREATED")

    print(
        OUTPUT_DIR / "geographic_state_analysis.csv"
    )

    print(
        OUTPUT_DIR / "geographic_region_analysis.csv"
    )

    print(
        OUTPUT_DIR / "geographic_city_analysis.csv"
    )

    print(
        OUTPUT_DIR / "geographic_summary.csv"
    )


# ==========================================
# 11. MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    print("\n")

    print("=" * 55)

    print("       CANDYPROFIT ANALYTICS")

    print("       GEOGRAPHIC ANALYSIS")

    print("=" * 55)

    # Load dataset
    raw_data = load_dataset()

    # Prepare dataset
    clean_data = prepare_data(raw_data)

    # Calculate overall totals
    total_sales = clean_data["Sales"].sum()

    total_profit = clean_data["Gross Profit"].sum()

    # State / province analysis
    state = analyze_states(
        clean_data,
        total_sales,
        total_profit
    )

    # Region analysis
    region = analyze_regions(
        clean_data,
        total_sales,
        total_profit
    )

    # City analysis
    city = analyze_cities(
        clean_data,
        total_sales,
        total_profit
    )

    # Geographic summary
    summary = calculate_geographic_summary(
        clean_data,
        state,
        region,
        city,
        total_sales,
        total_profit
    )

    # Save analysis files
    save_results(
        state,
        region,
        city,
        summary
    )

    # Create chart
    create_geographic_chart(
        state,
        region
    )

    # --------------------------------------
    # DISPLAY PROJECT SUMMARY
    # --------------------------------------

    print("\nGEOGRAPHIC PROJECT SUMMARY")

    print(
        "Analysis records:",
        len(clean_data)
    )

    print(
        "State/Province Jurisdictions:",
        len(state)
    )

    print(
        "Countries:",
        clean_data["Country/Region"].nunique()
    )

    print(
        "Regions:",
        len(region)
    )

    print(
        "Cities:",
        len(city)
    )

    print(
        "Total Sales:",
        round(total_sales, 2)
    )

    print(
        "Total Gross Profit:",
        round(total_profit, 2)
    )

    # --------------------------------------
    # DISPLAY TOP 5 STATES / PROVINCES
    # --------------------------------------

    print("\nTOP 5 STATES / PROVINCES BY SALES")

    print(
        state[
            [
                "Country/Region",
                "State/Province",
                "Total_Sales",
                "Total_Gross_Profit",
                "Revenue_Contribution_Percent"
            ]
        ]
        .head(5)
        .to_string(index=False)
    )

    # --------------------------------------
    # DISPLAY REGIONAL SALES
    # --------------------------------------

    print("\nREGIONAL SALES PERFORMANCE")

    print(
        region[
            [
                "Region",
                "Total_Sales",
                "Total_Gross_Profit",
                "Revenue_Contribution_Percent"
            ]
        ].to_string(index=False)
    )

    print(
        "\nGeographic analysis completed successfully."
    )
