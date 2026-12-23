
from pathlib import Path
import pandas as pd

# ==================================================
# 1. PROJECT PATHS AND SETTINGS
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_FILE = PROJECT_ROOT / "data" / "Nassau Candy Distributor.csv"
OUTPUT_DIR = PROJECT_ROOT / "outputs"

# Small tolerance for financial rounding differences
PROFIT_TOLERANCE = 0.01


# ==================================================
# 2. REQUIRED DATASET COLUMNS
# ==================================================

REQUIRED_COLUMNS = [
    "Row ID",
    "Order ID",
    "Order Date",
    "Ship Date",
    "Ship Mode",
    "Customer ID",
    "Country/Region",
    "City",
    "State/Province",
    "Postal Code",
    "Division",
    "Region",
    "Product ID",
    "Product Name",
    "Sales",
    "Units",
    "Gross Profit",
    "Cost"
]


# ==================================================
# 3. PRODUCT AND FACTORY MAPPING
# Based on page 8 of the mentor guidelines
# ==================================================

PRODUCT_FACTORY = {
    "wonka bar - nutty crunch surprise": "Lot's O' Nuts",
    "wonka bar - fudge mallows": "Lot's O' Nuts",
    "wonka bar - scrumdiddlyumptious": "Lot's O' Nuts",
    "wonka bar - milk chocolate": "Wicked Choccy's",
    "wonka bar - triple dazzle caramel": "Wicked Choccy's",
    "laffy taffy": "Sugar Shack",
    "sweetarts": "Sugar Shack",
    "nerds": "Sugar Shack",
    "fun dip": "Sugar Shack",
    "fizzy lifting drinks": "Sugar Shack",
    "everlasting gobstopper": "Secret Factory",
    "hair toffee": "The Other Factory",
    "lickable wallpaper": "Secret Factory",
    "wonka gum": "Secret Factory",
    "kazookles": "The Other Factory"
}


# ==================================================
# 4. LOAD ORIGINAL DATASET
# ==================================================

def load_dataset():

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_FILE}"
        )

    df = pd.read_csv(DATA_FILE)

    print("Original Nassau Candy dataset loaded.")

    return df


# ==================================================
# 5. CLEAN AND VALIDATE DATA
# ==================================================

def clean_and_validate(df):

    df = df.copy()

    # Clean column names
    df.columns = df.columns.str.strip()

    # Check required columns
    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # ----------------------------------------------
    # A. Standardize text values
    # ----------------------------------------------

    text_columns = df.select_dtypes(
        include=["object"]
    ).columns

    for column in text_columns:

        df[column] = df[column].map(
            lambda value: " ".join(value.split())
            if isinstance(value, str)
            else value
        )

    # Standardize division labels
    division_mapping = {
        "chocolate": "Chocolate",
        "sugar": "Sugar",
        "other": "Other"
    }

    df["Division"] = (
        df["Division"]
        .astype("string")
        .str.strip()
        .str.casefold()
        .map(division_mapping)
        .fillna(df["Division"])
    )

    # Standardize product name spacing
    df["Product Name"] = (
        df["Product Name"]
        .astype("string")
        .str.replace(r"\s*-\s*", " - ", regex=True)
        .str.strip()
    )

    # ----------------------------------------------
    # B. Convert dates
    # ----------------------------------------------

    for column in ["Order Date", "Ship Date"]:

        df[column] = pd.to_datetime(
            df[column],
            errors="coerce",
            dayfirst=True
        )

    # ----------------------------------------------
    # C. Convert numeric columns
    # ----------------------------------------------

    numeric_columns = [
        "Sales",
        "Units",
        "Gross Profit",
        "Cost"
    ]

    for column in numeric_columns:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    # ----------------------------------------------
    # D. Check duplicate records
    # ----------------------------------------------

    df["Duplicate_Record"] = df.duplicated(
        subset=REQUIRED_COLUMNS,
        keep="first"
    )

    # ----------------------------------------------
    # E. Check missing dates
    # ----------------------------------------------

    df["Invalid_Date"] = (
        df["Order Date"].isna()
        | df["Ship Date"].isna()
    )

    # ----------------------------------------------
    # F. Check missing financial information
    # ----------------------------------------------

    financial_columns = [
        "Sales",
        "Cost",
        "Gross Profit"
    ]

    df["Missing_Financial_Data"] = (
        df[financial_columns].isna().any(axis=1)
    )

    # ----------------------------------------------
    # G. Validate sales and cost
    # ----------------------------------------------

    df["Invalid_Sales"] = (
        df["Sales"].isna()
        | (df["Sales"] <= 0)
    )

    df["Invalid_Cost"] = (
        df["Cost"].isna()
        | (df["Cost"] < 0)
    )

    # ----------------------------------------------
    # H. Handle missing and invalid units
    # ----------------------------------------------

    df["Missing_Units"] = df["Units"].isna()

    df["Invalid_Units"] = (
        df["Units"].isna()
        | (df["Units"] <= 0)
    )

    # Missing units remain missing.
    # We do not invent unit quantities.
    # Such records will not be used for
    # Profit per Unit calculations.

    # ----------------------------------------------
    # I. Validate gross profit
    # ----------------------------------------------

    expected_profit = df["Sales"] - df["Cost"]

    complete_financial_data = (
        df[financial_columns].notna().all(axis=1)
    )

    df["Invalid_Profit"] = (
        complete_financial_data
        & (
            (df["Gross Profit"] - expected_profit).abs()
            > PROFIT_TOLERANCE
        )
    )

    # ----------------------------------------------
    # J. Identify negative financial values
    # ----------------------------------------------

    df["Negative_Financial_Value"] = (
        (df[["Sales", "Cost", "Gross Profit"]] < 0)
        .fillna(False)
        .any(axis=1)
    )

    # ----------------------------------------------
    # K. Assign factory to each product
    # ----------------------------------------------

    product_lookup = {
        key: value
        for key, value in PRODUCT_FACTORY.items()
    }

    df["Factory"] = (
        df["Product Name"]
        .str.casefold()
        .map(product_lookup)
    )

    df["Unknown_Factory_Mapping"] = (
        df["Factory"].isna()
    )

    # ----------------------------------------------
    # L. Identify records ready for analysis
    # ----------------------------------------------

    df["Analysis_Eligible"] = ~(
        df["Duplicate_Record"]
        | df["Invalid_Sales"]
        | df["Invalid_Cost"]
        | df["Missing_Financial_Data"]
        | df["Invalid_Profit"]
    )

    # ----------------------------------------------
    # M. Create validation report
    # ----------------------------------------------

    report = {

        "Total Records": len(df),

        "Original Columns": len(REQUIRED_COLUMNS),

        "Duplicate Records": int(
            df["Duplicate_Record"].sum()
        ),

        "Missing Dates": int(
            df["Invalid_Date"].sum()
        ),

        "Missing Financial Records": int(
            df["Missing_Financial_Data"].sum()
        ),

        "Invalid Sales Records": int(
            df["Invalid_Sales"].sum()
        ),

        "Invalid Cost Records": int(
            df["Invalid_Cost"].sum()
        ),

        "Missing Units": int(
            df["Missing_Units"].sum()
        ),

        "Invalid Units": int(
            df["Invalid_Units"].sum()
        ),

        "Invalid Profit Records": int(
            df["Invalid_Profit"].sum()
        ),

        "Negative Financial Values": int(
            df["Negative_Financial_Value"].sum()
        ),

        "Unknown Factory Mappings": int(
            df["Unknown_Factory_Mapping"].sum()
        ),

        "Eligible Analysis Records": int(
            df["Analysis_Eligible"].sum()
        ),

        "Excluded Analysis Records": int(
            (~df["Analysis_Eligible"]).sum()
        )
    }

    return df, report


# ==================================================
# 6. SAVE OUTPUT FILES
# ==================================================

def save_output_files(validated_df):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # File 1: All records with validation flags
    validated_file = (
        OUTPUT_DIR / "validated_nassau_data.csv"
    )

    validated_df.to_csv(
        validated_file,
        index=False
    )

    # File 2: Records eligible for profitability analysis
    analysis_df = validated_df.loc[
        validated_df["Analysis_Eligible"]
    ].copy()

    analysis_file = (
        OUTPUT_DIR / "analysis_ready_nassau_data.csv"
    )

    analysis_df.to_csv(
        analysis_file,
        index=False
    )

    return validated_file, analysis_file


# ==================================================
# 7. MAIN PROGRAM
# ==================================================

if __name__ == "__main__":

    # Load original data
    raw_data = load_dataset()

    # Clean and validate
    validated_data, report = clean_and_validate(
        raw_data
    )

    # Save output files
    validated_file, analysis_file = save_output_files(
        validated_data
    )

    # Display report
    print("\n")
    print("=" * 55)
    print("       CANDYPROFIT ANALYTICS")
    print("          DATA VALIDATION REPORT")
    print("=" * 55)

    for key, value in report.items():

        print(f"{key}: {value}")

    print("=" * 55)

    print("\nOUTPUT FILES")

    print(f"\nValidated data: {validated_file}")

    print(f"Analysis-ready data: {analysis_file}")

    print("\nOriginal CSV remains unchanged.")
    print("\nData validation completed successfully.")
