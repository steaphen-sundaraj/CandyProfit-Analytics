
from pathlib import Path
import pandas as pd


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
        "Product ID",
        "Product Name",
        "Division",
        "Order Date",
        "Sales",
        "Units",
        "Cost",
        "Gross Profit"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    print("Analysis-ready dataset loaded successfully.")

    return df


# ==========================================
# 3. PREPARE DATA
# ==========================================

def prepare_data(df):

    df = df.copy()

    # Convert Order Date using the actual
    # format in analysis_ready_nassau_data.csv
    df["Order Date"] = pd.to_datetime(
        df["Order Date"],
        format="%Y-%m-%d",
        errors="coerce"
    )

    invalid_dates = df["Order Date"].isna().sum()

    print("Invalid Order Dates:", invalid_dates)

    # Convert financial and quantity columns
    numeric_columns = [
        "Sales",
        "Units",
        "Cost",
        "Gross Profit"
    ]

    for col in numeric_columns:

        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    # Remove records with missing required values
    df = df.dropna(
        subset=[
            "Product ID",
            "Product Name",
            "Division",
            "Order Date",
            "Sales",
            "Units",
            "Cost",
            "Gross Profit"
        ]
    ).copy()

    # Keep financially valid records
    df = df[
        (df["Sales"] > 0)
        & (df["Units"] > 0)
        & (df["Cost"] >= 0)
    ].copy()

    print("Valid analysis records:", len(df))

    return df


# ==========================================
# 4. PRODUCT PROFITABILITY ANALYSIS
# ==========================================

def analyze_product_profitability(df):

    product = (
        df.groupby(
            [
                "Product ID",
                "Product Name",
                "Division"
            ],
            as_index=False
        )
        .agg(
            Total_Sales=("Sales", "sum"),
            Total_Units=("Units", "sum"),
            Total_Cost=("Cost", "sum"),
            Total_Gross_Profit=("Gross Profit", "sum")
        )
    )

    # Gross margin percentage
    product["Gross_Margin_Percent"] = (
        product["Total_Gross_Profit"]
        / product["Total_Sales"]
    ) * 100

    # Profit per unit
    product["Profit_Per_Unit"] = (
        product["Total_Gross_Profit"]
        / product["Total_Units"]
    )

    total_sales = product["Total_Sales"].sum()
    total_profit = product["Total_Gross_Profit"].sum()

    # Revenue contribution
    product["Revenue_Contribution_Percent"] = (
        product["Total_Sales"]
        / total_sales
    ) * 100

    # Profit contribution
    product["Profit_Contribution_Percent"] = (
        product["Total_Gross_Profit"]
        / total_profit
    ) * 100 if total_profit != 0 else 0

    # Gross profit ranking
    product["Gross_Profit_Rank"] = (
        product["Total_Gross_Profit"]
        .rank(method="min", ascending=False)
        .astype(int)
    )

    # Gross margin ranking
    product["Gross_Margin_Rank"] = (
        product["Gross_Margin_Percent"]
        .rank(method="min", ascending=False)
        .astype(int)
    )

    # Sort by gross profit
    product = product.sort_values(
        "Total_Gross_Profit",
        ascending=False
    ).reset_index(drop=True)

    return product


# ==========================================
# 5. MONTHLY MARGIN ANALYSIS
# ==========================================

def analyze_monthly_margin(df):

    monthly = df.copy()

    # Extract year and month from Order Date
    monthly["Year_Month"] = (
        monthly["Order Date"].dt.to_period("M").astype(str)
    )

    monthly_analysis = (
        monthly.groupby(
            ["Year_Month", "Division"],
            as_index=False
        )
        .agg(
            Total_Sales=("Sales", "sum"),
            Total_Cost=("Cost", "sum"),
            Total_Gross_Profit=("Gross Profit", "sum"),
            Total_Units=("Units", "sum")
        )
    )

    # Monthly gross margin
    monthly_analysis["Gross_Margin_Percent"] = (
        monthly_analysis["Total_Gross_Profit"]
        / monthly_analysis["Total_Sales"]
    ) * 100

    monthly_analysis = monthly_analysis.sort_values(
        ["Year_Month", "Division"]
    ).reset_index(drop=True)

    return monthly_analysis


# ==========================================
# 6. MARGIN VOLATILITY ANALYSIS
# ==========================================

def analyze_margin_volatility(monthly_analysis):

    volatility = (
        monthly_analysis.groupby(
            "Division",
            as_index=False
        )
        .agg(
            Margin_Volatility=(
                "Gross_Margin_Percent",
                "std"
            ),
            Months_Observed=(
                "Year_Month",
                "nunique"
            )
        )
    )

    return volatility


# ==========================================
# 7. ADD PRODUCT MARGIN VOLATILITY
# ==========================================

def add_product_volatility(df, product):

    monthly_product = df.copy()

    monthly_product["Year_Month"] = (
        monthly_product["Order Date"]
        .dt.to_period("M")
        .astype(str)
    )

    monthly_product = (
        monthly_product.groupby(
            [
                "Product ID",
                "Product Name",
                "Division",
                "Year_Month"
            ],
            as_index=False
        )
        .agg(
            Monthly_Sales=("Sales", "sum"),
            Monthly_Gross_Profit=("Gross Profit", "sum")
        )
    )

    monthly_product["Monthly_Gross_Margin"] = (
        monthly_product["Monthly_Gross_Profit"]
        / monthly_product["Monthly_Sales"]
    ) * 100

    product_volatility = (
        monthly_product.groupby(
            ["Product ID", "Product Name", "Division"],
            as_index=False
        )
        .agg(
            Margin_Volatility=(
                "Monthly_Gross_Margin",
                "std"
            ),
            Months_Observed=(
                "Year_Month",
                "nunique"
            )
        )
    )

    product = product.merge(
        product_volatility,
        on=["Product ID", "Product Name", "Division"],
        how="left"
    )

    return product


# ==========================================
# 8. DIVISION PERFORMANCE ANALYSIS
# ==========================================

def analyze_division_performance(df):

    division = (
        df.groupby(
            "Division",
            as_index=False
        )
        .agg(
            Total_Sales=("Sales", "sum"),
            Total_Units=("Units", "sum"),
            Total_Cost=("Cost", "sum"),
            Total_Gross_Profit=("Gross Profit", "sum")
        )
    )

    total_sales = division["Total_Sales"].sum()
    total_profit = division["Total_Gross_Profit"].sum()

    # Overall division gross margin
    division["Gross_Margin_Percent"] = (
        division["Total_Gross_Profit"]
        / division["Total_Sales"]
    ) * 100

    # Revenue contribution
    division["Revenue_Contribution_Percent"] = (
        division["Total_Sales"]
        / total_sales
    ) * 100

    # Profit contribution
    division["Profit_Contribution_Percent"] = (
        division["Total_Gross_Profit"]
        / total_profit
    ) * 100 if total_profit != 0 else 0

    # Profit per unit
    division["Profit_Per_Unit"] = (
        division["Total_Gross_Profit"]
        / division["Total_Units"]
    )

    # Average product margin within each division
    product_margins = (
        df.groupby(
            ["Division", "Product ID"]
        )
        .agg(
            Product_Sales=("Sales", "sum"),
            Product_Profit=("Gross Profit", "sum")
        )
        .reset_index()
    )

    product_margins["Product_Margin"] = (
        product_margins["Product_Profit"]
        / product_margins["Product_Sales"]
    ) * 100

    average_margin = (
        product_margins.groupby("Division")[
            "Product_Margin"
        ]
        .mean()
        .reset_index()
        .rename(
            columns={
                "Product_Margin":
                "Average_Product_Margin_Percent"
            }
        )
    )

    division = division.merge(
        average_margin,
        on="Division",
        how="left"
    )

    division = division.sort_values(
        "Total_Gross_Profit",
        ascending=False
    ).reset_index(drop=True)

    return division


# ==========================================
# 9. SAVE OUTPUT FILES
# ==========================================

def save_results(
    product,
    division,
    volatility,
    monthly
):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    product.to_csv(
        OUTPUT_DIR / "product_profitability.csv",
        index=False
    )

    division.to_csv(
        OUTPUT_DIR / "division_performance.csv",
        index=False
    )

    volatility.to_csv(
        OUTPUT_DIR / "margin_volatility.csv",
        index=False
    )

    monthly.to_csv(
        OUTPUT_DIR / "monthly_margin_analysis.csv",
        index=False
    )

    print("\nPROFITABILITY OUTPUT FILES CREATED")

    print(OUTPUT_DIR / "product_profitability.csv")
    print(OUTPUT_DIR / "division_performance.csv")
    print(OUTPUT_DIR / "margin_volatility.csv")
    print(OUTPUT_DIR / "monthly_margin_analysis.csv")


# ==========================================
# 10. MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    print("\n")
    print("=" * 55)
    print("       CANDYPROFIT ANALYTICS")
    print("       PROFITABILITY ANALYSIS")
    print("=" * 55)

    # Load dataset
    raw_data = load_dataset()

    # Prepare dataset
    clean_data = prepare_data(raw_data)

    # Product profitability
    product = analyze_product_profitability(clean_data)

    # Monthly margin analysis
    monthly = analyze_monthly_margin(clean_data)

    # Margin volatility
    volatility = analyze_margin_volatility(monthly)

    # Product-level monthly margin volatility
    product = add_product_volatility(
        clean_data,
        product
    )

    # Division performance
    division = analyze_division_performance(clean_data)

    # Save output files
    save_results(
        product,
        division,
        volatility,
        monthly
    )

    # ======================================
    # PROJECT SUMMARY
    # ======================================

    total_sales = clean_data["Sales"].sum()
    total_profit = clean_data["Gross Profit"].sum()

    overall_margin = (
        total_profit / total_sales
    ) * 100 if total_sales != 0 else 0

    print("\nPROFITABILITY PROJECT SUMMARY")

    print("Analysis records:", len(clean_data))

    print("Total products:", len(product))

    print("Total divisions:", len(division))

    print("Total Sales:", round(total_sales, 2))

    print("Total Gross Profit:", round(total_profit, 2))

    print("Overall Gross Margin:", round(overall_margin, 2), "%")

    print("Monthly analysis records:", len(monthly))

    print(
        "Monthly analysis date range:",
        monthly["Year_Month"].min(),
        "to",
        monthly["Year_Month"].max()
    )

    print("\nTOP 5 PRODUCTS BY GROSS PROFIT")

    print(
        product[
            [
                "Product Name",
                "Total_Sales",
                "Total_Gross_Profit",
                "Gross_Margin_Percent",
                "Gross_Profit_Rank"
            ]
        ]
        .head(5)
        .to_string(index=False)
    )

    print("\nDIVISION PERFORMANCE")

    print(
        division[
            [
                "Division",
                "Total_Sales",
                "Total_Gross_Profit",
                "Gross_Margin_Percent",
                "Revenue_Contribution_Percent"
            ]
        ].to_string(index=False)
    )

    print("\nProfitability analysis completed successfully.")
