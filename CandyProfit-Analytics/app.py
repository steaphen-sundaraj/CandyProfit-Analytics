import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
import textwrap

# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="CandyProfit Analytics",
    page_icon="🍬",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"

# Responsive styling for a cleaner, presentation-ready dashboard.
st.markdown(
    """
    <style>
    .block-container {padding-top: 1.6rem; padding-bottom: 2.5rem; max-width: 1500px;}
    [data-testid="stMetric"] {background: rgba(128,128,128,.07); padding: 14px 16px; border-radius: 12px; border: 1px solid rgba(128,128,128,.16); min-width: 0;}
    [data-testid="stMetricLabel"] {font-size: .88rem !important; white-space: normal !important;}
    [data-testid="stMetricValue"] {font-size: clamp(1.15rem, 2vw, 1.8rem) !important; line-height: 1.2 !important; white-space: normal !important; overflow-wrap: anywhere !important;}
    [data-testid="stSidebar"] {border-right: 1px solid rgba(128,128,128,.18);}
    div[data-testid="stDataFrame"] {border: 1px solid rgba(128,128,128,.18); border-radius: 10px; overflow: hidden; max-width: 100%;}
    div[data-testid="stPlotlyChart"], div[data-testid="stVegaLiteChart"] {border-radius: 10px;}
    h1 {letter-spacing: -.03em;}
    @media (max-width: 900px) {
        [data-testid="stMetricValue"] {font-size: 1.15rem !important;}
        .block-container {padding-left: 1rem; padding-right: 1rem;}
    }
    @media print {
        [data-testid="stHorizontalBlock"], [data-testid="stMetric"],
        [data-testid="stDataFrame"], [data-testid="stImage"] {
            break-inside: avoid !important; page-break-inside: avoid !important;
        }
        h1, h2, h3 {break-after: avoid !important; page-break-after: avoid !important;}
    }
    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# 2. LOAD AND VALIDATE SOURCE DATA
# ============================================================

@st.cache_data
def load_data():
    file_path = OUTPUT_DIR / "analysis_ready_nassau_data.csv"

    df = pd.read_csv(file_path)

    required_columns = [
        "Order Date", "Division", "Product ID", "Product Name",
        "Sales", "Units", "Cost", "Gross Profit",
        "Country/Region", "State/Province",
        "Order ID", "Customer ID"
    ]

    missing_columns = [c for c in required_columns if c not in df.columns]
    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")

    for column in ["Sales", "Units", "Cost", "Gross Profit"]:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    # Keep only records approved by the project's validation process.
    if "Analysis_Eligible" in df.columns:
        eligible = df["Analysis_Eligible"].astype(str).str.strip().str.lower()
        df = df[eligible.isin(["true", "1", "yes"])].copy()

    df = df.dropna(subset=[
        "Order Date", "Product ID", "Product Name", "Division",
        "Sales", "Units", "Cost", "Gross Profit"
    ])

    df = df[
        (df["Sales"] > 0) &
        (df["Units"] > 0) &
        (df["Cost"] >= 0)
    ].copy()

    # Standardize text fields used in filters and grouping.
    for column in [
        "Division", "Product ID", "Product Name",
        "Country/Region", "State/Province"
    ]:
        df[column] = df[column].astype(str).str.strip()

    return df


try:
    data = load_data()
except (FileNotFoundError, ValueError) as error:
    st.error(f"Unable to load analysis data: {error}")
    st.stop()

if data.empty:
    st.error("The validated analysis dataset contains no eligible records.")
    st.stop()


# ============================================================
# 3. HELPER FUNCTIONS
# ============================================================

def percentage(numerator, denominator):
    return numerator / denominator * 100 if denominator else 0


def show_horizontal_bar_chart(frame, label_column, value_column, title,
                              xlabel=None, height_per_item=0.38,
                              base_height=1.8, label_fontsize=8):
    """Render a horizontal bar chart with enough room for complete labels."""
    if frame.empty:
        st.info("There is no data available for this chart.")
        return

    chart_data = frame.sort_values(value_column, ascending=True).copy()
    # Wrap long product/location labels so they remain readable in two-column
    # charts and in browser-generated PDF exports.
    labels = [textwrap.fill(str(value), width=27) for value in chart_data[label_column]]
    fig_height = max(3.4, base_height + height_per_item * len(chart_data))
    fig, ax = plt.subplots(figsize=(12, fig_height))
    ax.barh(labels, chart_data[value_column])
    ax.set_title(title, pad=12, fontsize=12)
    if xlabel:
        ax.set_xlabel(xlabel)
    ax.tick_params(axis="y", labelsize=label_fontsize, pad=4)
    ax.tick_params(axis="x", labelsize=8)
    ax.grid(axis="x", alpha=0.25)
    ax.set_axisbelow(True)
    fig.subplots_adjust(left=0.34, right=0.98, top=0.90, bottom=0.14)
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


def aggregate_products(frame):
    result = (
        frame.groupby(
            ["Product ID", "Product Name", "Division"],
            as_index=False
        )
        .agg(
            Total_Sales=("Sales", "sum"),
            Total_Units=("Units", "sum"),
            Total_Cost=("Cost", "sum"),
            Total_Gross_Profit=("Gross Profit", "sum")
        )
    )

    result["Gross_Margin_Percent"] = (
        result["Total_Gross_Profit"] / result["Total_Sales"] * 100
    )
    result["Profit_Per_Unit"] = (
        result["Total_Gross_Profit"] / result["Total_Units"]
    )
    result["Cost_to_Sales_Percent"] = (
        result["Total_Cost"] / result["Total_Sales"] * 100
    )
    result["Revenue_Contribution_Percent"] = (
        result["Total_Sales"] / result["Total_Sales"].sum() * 100
    )

    total_profit = result["Total_Gross_Profit"].sum()
    result["Profit_Contribution_Percent"] = (
        result["Total_Gross_Profit"] / total_profit * 100
        if total_profit else 0
    )

    result["Gross_Profit_Rank"] = (
        result["Total_Gross_Profit"]
        .rank(method="min", ascending=False)
        .astype(int)
    )
    result["Gross_Margin_Rank"] = (
        result["Gross_Margin_Percent"]
        .rank(method="min", ascending=False)
        .astype(int)
    )

    return result


def add_margin_volatility(product_frame, transaction_frame):
    """Calculate sample standard deviation of monthly product margins."""
    monthly = transaction_frame.copy()
    monthly["Month"] = monthly["Order Date"].dt.to_period("M")

    monthly = (
        monthly.groupby(
            ["Product ID", "Product Name", "Month"],
            as_index=False
        )
        .agg(
            Monthly_Sales=("Sales", "sum"),
            Monthly_Profit=("Gross Profit", "sum")
        )
    )

    monthly["Monthly_Gross_Margin_Percent"] = (
        monthly["Monthly_Profit"] / monthly["Monthly_Sales"] * 100
    )

    volatility = (
        monthly.groupby(["Product ID", "Product Name"])
        ["Monthly_Gross_Margin_Percent"]
        .agg(Margin_Volatility="std", Months_Observed="count")
        .reset_index()
    )

    return product_frame.merge(
        volatility,
        on=["Product ID", "Product Name"],
        how="left"
    )


def create_pareto(frame, value_column, prefix):
    result = frame.sort_values(value_column, ascending=False).copy()
    total_value = result[value_column].sum()

    cumulative_column = f"Cumulative_{prefix}"
    percent_column = f"Cumulative_{prefix}_Percent"
    rank_column = f"{prefix}_Pareto_Rank"
    group_column = f"{prefix}_80_Percent_Group"

    result[cumulative_column] = result[value_column].cumsum()
    result[percent_column] = (
        result[cumulative_column] / total_value * 100
        if total_value else 0
    )
    result[rank_column] = range(1, len(result) + 1)

    previous_percent = (
        (result[cumulative_column] - result[value_column]) / total_value * 100
        if total_value else 0
    )
    result[group_column] = previous_percent < 80

    return result


def make_pareto_chart(frame, value_column, title, value_label):
    ordered = frame.sort_values(value_column, ascending=False).copy()
    total = ordered[value_column].sum()

    if ordered.empty or total == 0:
        st.info("There is not enough data to create this Pareto chart.")
        return

    ordered["Cumulative_Percent"] = (
        ordered[value_column].cumsum() / total * 100
    )

    fig, ax1 = plt.subplots(figsize=(11, 4.8))
    positions = range(len(ordered))

    ax1.bar(positions, ordered[value_column])
    ax1.set_ylabel(value_label)
    ax1.set_xlabel("Products (ranked from highest to lowest)")
    ax1.set_xticks(list(positions))
    ax1.set_xticklabels(
        ordered["Product Name"],
        rotation=55,
        ha="right",
        fontsize=8
    )
    ax1.set_title(title)

    ax2 = ax1.twinx()
    ax2.plot(
        list(positions),
        ordered["Cumulative_Percent"],
        marker="o"
    )
    ax2.axhline(80, linestyle="--", linewidth=1)
    ax2.set_ylabel("Cumulative contribution (%)")
    ax2.set_ylim(0, 110)

    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


def build_division_metrics(frame, product_frame):
    """Build division KPIs using only the currently filtered records."""
    division = (
        frame.groupby("Division", as_index=False)
        .agg(
            Total_Sales=("Sales", "sum"),
            Total_Units=("Units", "sum"),
            Total_Cost=("Cost", "sum"),
            Total_Gross_Profit=("Gross Profit", "sum")
        )
    )

    division["Gross_Margin_Percent"] = (
        division["Total_Gross_Profit"]
        .div(division["Total_Sales"].where(division["Total_Sales"] != 0))
        .mul(100)
        .fillna(0)
    )

    sales_total = division["Total_Sales"].sum()
    profit_total = division["Total_Gross_Profit"].sum()

    division["Revenue_Contribution_Percent"] = (
        division["Total_Sales"] / sales_total * 100 if sales_total else 0
    )
    division["Profit_Contribution_Percent"] = (
        division["Total_Gross_Profit"] / profit_total * 100
        if profit_total else 0
    )
    division["Profit_Per_Unit"] = (
        division["Total_Gross_Profit"]
        .div(division["Total_Units"].where(division["Total_Units"] != 0))
        .fillna(0)
    )

    # Calculate average product margin from the filtered product table,
    # not from a global variable that may contain a different filter scope.
    average_margin = (
        product_frame.groupby("Division")["Gross_Margin_Percent"]
        .mean()
        .rename("Average_Product_Margin_Percent")
    )
    return division.merge(
        average_margin, on="Division", how="left"
    ).sort_values("Total_Sales", ascending=False)


def build_geography(frame):
    geo = (
        frame.groupby(
            ["Country/Region", "State/Province"],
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

    geo["Gross_Margin_Percent"] = (
        geo["Total_Gross_Profit"] / geo["Total_Sales"] * 100
    )
    total_sales = geo["Total_Sales"].sum()
    total_profit = geo["Total_Gross_Profit"].sum()

    geo["Revenue_Contribution_Percent"] = (
        geo["Total_Sales"] / total_sales * 100 if total_sales else 0
    )
    geo["Profit_Contribution_Percent"] = (
        geo["Total_Gross_Profit"] / total_profit * 100
        if total_profit else 0
    )
    geo["Cost_to_Sales_Percent"] = (
        geo["Total_Cost"] / geo["Total_Sales"] * 100
    )

    return geo.sort_values("Total_Sales", ascending=False)


# ============================================================
# 4. DASHBOARD HEADER
# ============================================================

st.title("🍬 CandyProfit Analytics")
st.subheader("Product Line Profitability & Margin Performance Analysis")
st.caption("Nassau Candy Distributor | Business Intelligence Dashboard")
st.divider()


# ============================================================
# 5. SIDEBAR FILTERS
# ============================================================

st.sidebar.title("Dashboard Filters")
st.sidebar.caption("Use these filters to explore product performance.")

min_date = data["Order Date"].min().date()
max_date = data["Order Date"].max().date()
divisions_available = sorted(data["Division"].dropna().unique().tolist())


def reset_filters():
    st.session_state["date_filter"] = (min_date, max_date)
    st.session_state["division_filter"] = divisions_available
    st.session_state["margin_filter"] = 0.0
    st.session_state["product_search"] = ""


if "date_filter" not in st.session_state:
    st.session_state["date_filter"] = (min_date, max_date)
if "division_filter" not in st.session_state:
    st.session_state["division_filter"] = divisions_available
if "margin_filter" not in st.session_state:
    st.session_state["margin_filter"] = 0.0
if "product_search" not in st.session_state:
    st.session_state["product_search"] = ""

selected_dates = st.sidebar.date_input(
    "Select Order Date Range",
    min_value=min_date,
    max_value=max_date,
    key="date_filter"
)

selected_divisions = st.sidebar.multiselect(
    "Select Division",
    options=divisions_available,
    key="division_filter"
)

margin_threshold = st.sidebar.slider(
    "Minimum Gross Margin (%)",
    min_value=0.0,
    max_value=100.0,
    step=0.5,
    key="margin_filter"
)

product_search = st.sidebar.text_input(
    "Search Product Name or ID",
    placeholder="Enter product name or ID",
    key="product_search"
)

st.sidebar.divider()
st.sidebar.button(
    "Reset All Filters",
    use_container_width=True,
    on_click=reset_filters
)


# ============================================================
# 6. APPLY FILTERS
# ============================================================

if not isinstance(selected_dates, (tuple, list)) or len(selected_dates) != 2:
    st.warning("Please select both a start date and an end date.")
    st.stop()

start_date, end_date = selected_dates

if start_date > end_date:
    st.warning("Start date cannot be later than end date.")
    st.stop()

filtered_data = data[
    (data["Order Date"].dt.date >= start_date) &
    (data["Order Date"].dt.date <= end_date) &
    (data["Division"].isin(selected_divisions))
].copy()

if filtered_data.empty:
    st.warning("No records match the selected date and division filters.")
    st.stop()

# First calculate product margins for the selected date/division scope.
candidate_products = aggregate_products(filtered_data)

candidate_products = candidate_products[
    candidate_products["Gross_Margin_Percent"] >= margin_threshold
].copy()

if product_search.strip():
    search_text = product_search.strip()
    matches = (
        candidate_products["Product Name"].str.contains(
            search_text, case=False, na=False, regex=False
        ) |
        candidate_products["Product ID"].str.contains(
            search_text, case=False, na=False, regex=False
        )
    )
    candidate_products = candidate_products[matches].copy()

if candidate_products.empty:
    st.warning(
        "No products match these filters. Lower the margin threshold "
        "or change the product search."
    )
    st.stop()

selected_product_ids = candidate_products["Product ID"].unique()
filtered_data = filtered_data[
    filtered_data["Product ID"].isin(selected_product_ids)
].copy()

# All dashboard sections now use the same filtered transaction population.
product = aggregate_products(filtered_data)
product = add_margin_volatility(product, filtered_data)

total_sales = filtered_data["Sales"].sum()
total_profit = filtered_data["Gross Profit"].sum()
total_cost = filtered_data["Cost"].sum()
total_units = filtered_data["Units"].sum()
total_products = product["Product ID"].nunique()
overall_margin = percentage(total_profit, total_sales)


# ============================================================
# 7. BUSINESS PERFORMANCE KPIs
# ============================================================

st.header("Business Performance Overview")

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Revenue", f"${total_sales:,.2f}")
k2.metric("Total Gross Profit", f"${total_profit:,.2f}")
k3.metric("Overall Gross Margin", f"{overall_margin:.2f}%")
k4.metric("Total Products", f"{total_products:,}")

st.caption(
    f"Showing {len(filtered_data):,} transaction records "
    f"from {start_date} to {end_date}. "
    f"Total units: {total_units:,.0f} | Total cost: ${total_cost:,.2f}"
)
st.divider()


# ============================================================
# 8. PRODUCT PROFITABILITY OVERVIEW
# ============================================================

st.header("Product Profitability Overview")

margin_leaderboard = product.sort_values(
    "Gross_Margin_Percent", ascending=False
)

chart_metric = st.selectbox(
    "Choose the product ranking metric",
    options=["Gross margin (%)", "Gross profit ($)", "Revenue ($)", "Units sold"],
    index=0,
    help="Change the ranking chart to compare products using a different business metric."
)
metric_columns = {
    "Gross margin (%)": "Gross_Margin_Percent",
    "Gross profit ($)": "Total_Gross_Profit",
    "Revenue ($)": "Total_Sales",
    "Units sold": "Total_Units"
}
selected_metric_column = metric_columns[chart_metric]
ranked_products = product.sort_values(selected_metric_column, ascending=True)
st.caption(f"Showing product ranking by **{chart_metric}**. Use the sidebar filters to change the products included.")
show_horizontal_bar_chart(
    ranked_products, "Product Name", selected_metric_column,
    f"Product ranking by {chart_metric}", chart_metric,
    height_per_item=0.48, base_height=2.4, label_fontsize=10
)

left, right = st.columns(2)

with left:
    st.subheader("Product Margin Leaderboard")
    show_horizontal_bar_chart(
        margin_leaderboard, "Product Name", "Gross_Margin_Percent",
        "Gross Margin by Product", "Gross margin (%)",
        height_per_item=0.42, base_height=2.0, label_fontsize=8
    )

with right:
    st.subheader("Gross Profit by Product")
    show_horizontal_bar_chart(
        product, "Product Name", "Total_Gross_Profit",
        "Gross Profit by Product", "Gross profit ($)",
        height_per_item=0.42, base_height=2.0, label_fontsize=8
    )

st.subheader("Product-Level Profitability Table")
# Keep the main table compact enough to read without horizontal clipping.
product_display_columns = [
    "Product Name", "Division", "Total_Sales",
    "Total_Gross_Profit", "Gross_Margin_Percent"
]
product_table = (
    product.sort_values("Total_Gross_Profit", ascending=False)
    .loc[:, product_display_columns].round(2)
    .rename(columns={
        "Product Name": "Product",
        "Total_Sales": "Revenue ($)",
        "Total_Gross_Profit": "Gross profit ($)",
        "Gross_Margin_Percent": "Gross margin (%)"
    })
)
product_table["Revenue ($)"] = product_table["Revenue ($)"].map(lambda value: f"${value:,.2f}")
product_table["Gross profit ($)"] = product_table["Gross profit ($)"].map(lambda value: f"${value:,.2f}")
product_table["Gross margin (%)"] = product_table["Gross margin (%)"].map(lambda value: f"{value:.2f}%")
# Static tables print more reliably than wide interactive grids in PDF exports.
st.table(product_table)
with st.expander("View product IDs and additional profitability metrics"):
    st.dataframe(
        product.sort_values("Total_Gross_Profit", ascending=False).round(4),
        use_container_width=True, hide_index=True, height=360
    )

download_col1, download_col2 = st.columns(2)
with download_col1:
    st.download_button(
        "Download filtered transactions (CSV)",
        data=filtered_data.to_csv(index=False).encode("utf-8-sig"),
        file_name="candyprofit_filtered_transactions.csv",
        mime="text/csv",
        use_container_width=True
    )
with download_col2:
    st.download_button(
        "Download product profitability (CSV)",
        data=product.to_csv(index=False).encode("utf-8-sig"),
        file_name="candyprofit_product_profitability.csv",
        mime="text/csv",
        use_container_width=True
    )

st.subheader("Interactive Product Drill-down")
product_options = product.sort_values(["Product Name", "Product ID"])
product_labels = {
    f"{row['Product Name']}  |  ID: {row['Product ID']}": row["Product ID"]
    for _, row in product_options.iterrows()
}
selected_product_label = st.selectbox(
    "Select a product to inspect",
    options=list(product_labels.keys()),
    key="product_drilldown"
)
selected_product_id = product_labels[selected_product_label]
selected_product = product.loc[product["Product ID"] == selected_product_id].iloc[0]
d1, d2, d3, d4 = st.columns(4)
d1.metric("Revenue", f"${selected_product['Total_Sales']:,.2f}")
d2.metric("Gross profit", f"${selected_product['Total_Gross_Profit']:,.2f}")
d3.metric("Gross margin", f"{selected_product['Gross_Margin_Percent']:.2f}%")
d4.metric("Units sold", f"{selected_product['Total_Units']:,.0f}")

with st.expander("View all product profitability metrics"):
    all_product_columns = [
        "Product ID", "Product Name", "Division",
        "Total_Sales", "Total_Units", "Total_Cost",
        "Total_Gross_Profit", "Gross_Margin_Percent",
        "Profit_Per_Unit", "Revenue_Contribution_Percent",
        "Profit_Contribution_Percent", "Gross_Profit_Rank",
        "Gross_Margin_Rank", "Margin_Volatility", "Months_Observed"
    ]

    # Use .loc with a list of column names. This prevents Pandas from
    # interpreting the column names as one tuple and raising a KeyError.
    missing_product_columns = [
        column for column in all_product_columns
        if column not in product.columns
    ]
    if missing_product_columns:
        st.warning(
            "Some optional product metrics are unavailable: "
            + ", ".join(missing_product_columns)
        )
        available_product_columns = [
            column for column in all_product_columns
            if column in product.columns
        ]
    else:
        available_product_columns = all_product_columns

    detailed_product_table = (
        product.sort_values("Total_Gross_Profit", ascending=False)
        .loc[:, available_product_columns]
        .round(4)
    )
    st.dataframe(
        detailed_product_table,
        use_container_width=True,
        hide_index=True,
        height=420
    )

st.caption(
    "Margin volatility is the sample standard deviation of monthly product "
    "gross margins. It is blank when only one month is available."
)



# ============================================================
# 9. DIVISION PERFORMANCE
# ============================================================

st.divider()
st.header("Division Performance Dashboard")

division = build_division_metrics(filtered_data, product)

left, right = st.columns(2)

with left:
    st.subheader("Revenue Contribution vs Profit Contribution")

    fig, ax = plt.subplots(figsize=(8, 4.8))
    positions = range(len(division))
    bar_width = 0.36

    ax.bar(
        [p - bar_width / 2 for p in positions],
        division["Revenue_Contribution_Percent"],
        width=bar_width,
        label="Revenue contribution"
    )

    ax.bar(
        [p + bar_width / 2 for p in positions],
        division["Profit_Contribution_Percent"],
        width=bar_width,
        label="Profit contribution"
    )

    ax.set_xticks(list(positions))
    ax.set_xticklabels(division["Division"], rotation=0)
    ax.set_ylabel("Contribution (%)")
    ax.set_ylim(0, 105)
    ax.set_title("Revenue vs Profit Contribution by Division")
    ax.legend()
    ax.grid(axis="y", alpha=0.25)

    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


with right:
    st.subheader("Average Product Margin by Division")

    margin_chart = division.sort_values(
        "Average_Product_Margin_Percent",
        ascending=True
    )

    fig, ax = plt.subplots(figsize=(8, 4.8))

    ax.barh(
        margin_chart["Division"],
        margin_chart["Average_Product_Margin_Percent"]
    )

    ax.set_xlabel("Average product gross margin (%)")
    ax.set_title("Average Product Margin by Division")
    ax.grid(axis="x", alpha=0.25)

    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


# ------------------------------------------------------------
# MARGIN DISTRIBUTION BY DIVISION
# Compatible with older and newer Matplotlib versions
# ------------------------------------------------------------

st.subheader("Margin Distribution by Division")

fig, ax = plt.subplots(figsize=(9, 4.5))

box_labels = sorted(product["Division"].unique())

box_data = [
    product.loc[
        product["Division"] == division_name,
        "Gross_Margin_Percent"
    ].dropna().values
    for division_name in box_labels
]

valid_data = [
    (values, label)
    for values, label in zip(box_data, box_labels)
    if len(values) > 0
]

if valid_data:

    valid_box_data = [item[0] for item in valid_data]
    valid_box_labels = [item[1] for item in valid_data]

    ax.boxplot(
        valid_box_data,
        showmeans=True
    )

    # Set category labels separately to avoid Matplotlib
    # labels / tick_labels version compatibility issues.
    ax.set_xticks(
        range(1, len(valid_box_labels) + 1)
    )

    ax.set_xticklabels(
        valid_box_labels
    )

    ax.set_ylabel("Gross margin (%)")

    ax.set_title(
        "Product Gross Margin Distribution Across Divisions"
    )

    ax.grid(
        axis="y",
        alpha=0.25
    )

    fig.tight_layout()

    st.pyplot(
        fig,
        use_container_width=True
    )

else:
    st.info(
        "Not enough data to display the margin distribution."
    )

plt.close(fig)


# ------------------------------------------------------------
# DIVISION PERFORMANCE TABLE
# ------------------------------------------------------------

division_display_columns = [
    "Division",
    "Total_Sales",
    "Total_Gross_Profit",
    "Gross_Margin_Percent"
]

division_table = (
    division.loc[:, division_display_columns]
    .round(2)
    .rename(columns={
        "Total_Sales": "Revenue ($)",
        "Total_Gross_Profit": "Gross profit ($)",
        "Gross_Margin_Percent": "Gross margin (%)"
    })
)

division_table["Revenue ($)"] = (
    division_table["Revenue ($)"]
    .map(lambda value: f"${value:,.2f}")
)

division_table["Gross profit ($)"] = (
    division_table["Gross profit ($)"]
    .map(lambda value: f"${value:,.2f}")
)

division_table["Gross margin (%)"] = (
    division_table["Gross margin (%)"]
    .map(lambda value: f"{value:.2f}%")
)

st.table(division_table)



# ============================================================
# 10. COST VS MARGIN DIAGNOSTICS
# ============================================================

st.divider()
st.header("Cost vs Margin Diagnostics")

product["Cost_to_Sales_Percent"] = (
    product["Total_Cost"] / product["Total_Sales"] * 100
)

median_sales = product["Total_Sales"].median()
median_margin = product["Gross_Margin_Percent"].median()
median_cost_ratio = product["Cost_to_Sales_Percent"].median()
median_profit = product["Total_Gross_Profit"].median()

def classify_product(row):
    high_sales = row["Total_Sales"] >= median_sales
    low_margin = row["Gross_Margin_Percent"] < median_margin
    high_cost_ratio = row["Cost_to_Sales_Percent"] > median_cost_ratio
    low_sales = row["Total_Sales"] < median_sales
    low_profit = row["Total_Gross_Profit"] < median_profit

    if high_sales and low_margin:
        return "High sales / Low margin - pricing review"
    if high_cost_ratio and low_margin:
        return "Cost-heavy / Margin-poor - cost review"
    if low_sales and low_profit:
        return "Low sales / Low profit - portfolio review"
    return "No immediate flag"

product["Margin_Risk_Flag"] = product.apply(classify_product, axis=1)

left, right = st.columns(2)

with left:
    st.subheader("Cost vs Sales Scatter Plot")
    fig, ax = plt.subplots(figsize=(7, 5))
    scatter = ax.scatter(
        product["Total_Sales"],
        product["Total_Cost"],
        c=product["Gross_Margin_Percent"],
        s=70,
        alpha=0.8
    )
    ax.set_xlabel("Total sales ($)")
    ax.set_ylabel("Total cost ($)")
    ax.set_title("Product Cost vs Sales")
    ax.axvline(median_sales, linestyle="--", linewidth=1)
    ax.axhline(product["Total_Cost"].median(), linestyle=":", linewidth=1)
    fig.colorbar(scatter, ax=ax, label="Gross margin (%)")
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

with right:
    st.subheader("Cost-to-Sales Ratio by Product")
    show_horizontal_bar_chart(
        product, "Product Name", "Cost_to_Sales_Percent",
        "Cost-to-Sales Ratio by Product", "Cost to sales (%)",
        height_per_item=0.42, base_height=2.0, label_fontsize=8
    )

st.subheader("Products Requiring Review")
risk_products = product[
    product["Margin_Risk_Flag"] != "No immediate flag"
].sort_values("Gross_Margin_Percent")

if risk_products.empty:
    st.success("No products are flagged using the current filtered-data medians.")
else:
    risk_display = risk_products[[
        "Product Name", "Division", "Gross_Margin_Percent"
    ]].round(2).rename(columns={
        "Product Name": "Product",
        "Gross_Margin_Percent": "Gross margin (%)"
    })
    risk_display["Gross margin (%)"] = risk_display["Gross margin (%)"].map(lambda value: f"{value:.2f}%")
    st.table(risk_display)
    with st.expander("View complete review metrics, including IDs and costs"):
        st.dataframe(
            risk_products.round(4), use_container_width=True,
            hide_index=True, height=340
        )

st.caption(
    "Risk flags use the median sales, gross margin, cost-to-sales ratio, "
    "and profit of the currently filtered products as comparison benchmarks. "
    "They are screening indicators, not proof of a pricing or manufacturing problem."
)


# ============================================================
# 11. PROFIT CONCENTRATION / PARETO ANALYSIS
# ============================================================

st.divider()
st.header("Profit Concentration Analysis")

profit_pareto = create_pareto(
    product, "Total_Gross_Profit", "Gross_Profit"
)
revenue_pareto = create_pareto(
    product, "Total_Sales", "Revenue"
)

left, right = st.columns(2)

with left:
    st.subheader("Profit Pareto Chart")
    make_pareto_chart(
        product,
        "Total_Gross_Profit",
        "Product Contribution to Gross Profit",
        "Gross profit ($)"
    )

with right:
    st.subheader("Revenue Pareto Chart")
    make_pareto_chart(
        product,
        "Total_Sales",
        "Product Contribution to Revenue",
        "Revenue ($)"
    )

profit_80_count = int(profit_pareto["Gross_Profit_80_Percent_Group"].sum())
revenue_80_count = int(revenue_pareto["Revenue_80_Percent_Group"].sum())

profit_80_share = (
    profit_pareto.loc[
        profit_pareto["Gross_Profit_80_Percent_Group"],
        "Total_Gross_Profit"
    ].sum() / total_profit * 100 if total_profit else 0
)
revenue_80_share = (
    revenue_pareto.loc[
        revenue_pareto["Revenue_80_Percent_Group"],
        "Total_Sales"
    ].sum() / total_sales * 100 if total_sales else 0
)

p1, p2, p3, p4 = st.columns(4)
p1.metric("Products covering ~80% of profit", profit_80_count)
p2.metric("Profit share of those products", f"{profit_80_share:.2f}%")
p3.metric("Products covering ~80% of revenue", revenue_80_count)
p4.metric("Revenue share of those products", f"{revenue_80_share:.2f}%")

with st.expander("View detailed profit and revenue Pareto tables"):
    st.subheader("Profit Pareto Table")
    st.dataframe(profit_pareto.round(4), use_container_width=True, hide_index=True)
    st.subheader("Revenue Pareto Table")
    st.dataframe(revenue_pareto.round(4), use_container_width=True, hide_index=True)

st.caption(
    "The 80% group includes the product that causes cumulative contribution "
    "to reach or cross the 80% threshold. Contributions are recalculated "
    "within the currently selected filters."
)


# ============================================================
# 12. GEOGRAPHIC CONCENTRATION
# ============================================================

st.divider()
st.header("Geographic Performance & Concentration")

geographic = build_geography(filtered_data)
if geographic.empty:
    st.info("No geographic records are available for the current filters.")
    st.stop()

top_state = geographic.iloc[0]

# Put the summary cards before the charts so PDF page breaks cannot cover them.
g1, g2, g3 = st.columns(3)
g1.metric("States / Provinces", f"{len(geographic):,}")
g2.metric("Top State / Province", top_state["State/Province"])
g3.metric(
    "Top Location Revenue Share",
    f"{top_state['Revenue_Contribution_Percent']:.2f}%"
)

st.divider()
left, right = st.columns(2)

with left:
    st.subheader("Top 10 States / Provinces by Revenue")
    top_states = geographic.head(10).copy()
    top_states["Location"] = (
        top_states["State/Province"] + " (" +
        top_states["Country/Region"] + ")"
    )
    show_horizontal_bar_chart(
        top_states, "Location", "Total_Sales",
        "Top 10 States / Provinces by Revenue", "Revenue ($)",
        height_per_item=0.46, base_height=2.0, label_fontsize=8
    )

with right:
    st.subheader("Revenue by Region")
    if "Region" in filtered_data.columns:
        regional = (
            filtered_data.groupby(
                ["Country/Region", "Region"],
                as_index=False
            )
            .agg(Total_Sales=("Sales", "sum"))
            .sort_values("Total_Sales", ascending=False)
        )
        regional["Location Region"] = (
            regional["Region"].astype(str) + " (" +
            regional["Country/Region"].astype(str) + ")"
        )
        show_horizontal_bar_chart(
            regional, "Location Region", "Total_Sales",
            "Revenue by Region", "Revenue ($)",
            height_per_item=0.46, base_height=2.0, label_fontsize=8
        )
    else:
        st.info("The Region field is not available in the analysis dataset.")

st.subheader("State / Province Performance Table")
geo_metric_choice = st.selectbox(
    "Rank locations by",
    options=["Revenue", "Gross profit", "Gross margin", "Orders", "Customers"],
    key="geo_metric_choice"
)
geo_metric_columns = {
    "Revenue": "Total_Sales",
    "Gross profit": "Total_Gross_Profit",
    "Gross margin": "Gross_Margin_Percent",
    "Orders": "Total_Orders",
    "Customers": "Total_Customers"
}
geo_top_n = st.slider(
    "Number of locations to display", min_value=5,
    max_value=max(5, min(30, len(geographic))), value=min(10, max(5, len(geographic))),
    key="geo_top_n"
)
geo_table_view = geographic.sort_values(
    geo_metric_columns[geo_metric_choice], ascending=False
).head(geo_top_n)
selected_geo_column = geo_metric_columns[geo_metric_choice]
geo_table_view = geo_table_view.loc[:, [
    "Country/Region", "State/Province", selected_geo_column
]].rename(columns={
    "Country/Region": "Country",
    "State/Province": "State / Province",
    selected_geo_column: geo_metric_choice
}).round(2)
if geo_metric_choice in ["Revenue", "Gross profit"]:
    geo_table_view[geo_metric_choice] = geo_table_view[geo_metric_choice].map(lambda value: f"${value:,.2f}")
elif geo_metric_choice == "Gross margin":
    geo_table_view[geo_metric_choice] = geo_table_view[geo_metric_choice].map(lambda value: f"{value:.2f}%")
else:
    geo_table_view[geo_metric_choice] = geo_table_view[geo_metric_choice].map(lambda value: f"{value:,.0f}")
st.table(geo_table_view)

with st.expander("View orders, customers and all geographic performance metrics"):
    st.dataframe(
        geographic.sort_values(geo_metric_columns[geo_metric_choice], ascending=False).round(4),
        use_container_width=True,
        hide_index=True,
        height=420
    )
    st.download_button(
        "Download geographic analysis (CSV)",
        data=geographic.to_csv(index=False).encode("utf-8-sig"),
        file_name="candyprofit_geographic_analysis.csv",
        mime="text/csv",
        use_container_width=True
    )

st.caption(
    "Geographic concentration is calculated from the currently filtered "
    "transactions. Regional figures are grouped by both country and region "
    "to avoid combining identical region labels across different countries."
)


# ============================================================
# 13. FACTORY LOCATIONS & PRODUCT-FACTORY CORRELATION
# ============================================================

st.divider()
st.header("Factory Locations & Product–Factory Mapping")
st.caption(
    "Factory coordinates and product-to-factory assignments below are taken "
    "from the supplied Unified Mentor project guidelines. They are presented "
    "as the project's reference mapping, not independently verified facility data."
)

factory_locations = pd.DataFrame([
    {"Factory": "Lot's O' Nuts", "Latitude": 32.881893, "Longitude": -111.768036},
    {"Factory": "Wicked Choccy's", "Latitude": 32.076176, "Longitude": -81.088371},
    {"Factory": "Sugar Shack", "Latitude": 48.119140, "Longitude": -96.181150},
    {"Factory": "Secret Factory", "Latitude": 41.446333, "Longitude": -90.565487},
    {"Factory": "The Other Factory", "Latitude": 35.117500, "Longitude": -89.971107},
])

product_factory_mapping = pd.DataFrame([
    {"Division": "Chocolate", "Product Name": "Wonka Bar - Nutty Crunch Surprise", "Factory": "Lot's O' Nuts"},
    {"Division": "Chocolate", "Product Name": "Wonka Bar - Fudge Mallows", "Factory": "Lot's O' Nuts"},
    {"Division": "Chocolate", "Product Name": "Wonka Bar - Scrumdiddlyumptious", "Factory": "Lot's O' Nuts"},
    {"Division": "Chocolate", "Product Name": "Wonka Bar - Milk Chocolate", "Factory": "Wicked Choccy's"},
    {"Division": "Chocolate", "Product Name": "Wonka Bar - Triple Dazzle Caramel", "Factory": "Wicked Choccy's"},
    {"Division": "Sugar", "Product Name": "Laffy Taffy", "Factory": "Sugar Shack"},
    {"Division": "Sugar", "Product Name": "SweeTARTS", "Factory": "Sugar Shack"},
    {"Division": "Sugar", "Product Name": "Nerds", "Factory": "Sugar Shack"},
    {"Division": "Sugar", "Product Name": "Fun Dip", "Factory": "Sugar Shack"},
    {"Division": "Other", "Product Name": "Fizzy Lifting Drinks", "Factory": "Sugar Shack"},
    {"Division": "Sugar", "Product Name": "Everlasting Gobstopper", "Factory": "Secret Factory"},
    {"Division": "Sugar", "Product Name": "Hair Toffee", "Factory": "The Other Factory"},
    {"Division": "Other", "Product Name": "Lickable Wallpaper", "Factory": "Secret Factory"},
    {"Division": "Other", "Product Name": "Wonka Gum", "Factory": "Secret Factory"},
    {"Division": "Other", "Product Name": "Kazookles", "Factory": "The Other Factory"},
])

# Show the supplied factory locations on an interactive map.
f1, f2, f3 = st.columns(3)
f1.metric("Factories in reference mapping", len(factory_locations))
f2.metric("Mapped products", len(product_factory_mapping))
f3.metric("Divisions represented", product_factory_mapping["Division"].nunique())

st.subheader("Factory Location Map")
st.map(
    factory_locations.rename(columns={"Latitude": "latitude", "Longitude": "longitude"})[
        ["latitude", "longitude"]
    ],
    use_container_width=True
)

with st.expander("View factory coordinates"):
    coordinate_display = factory_locations.copy()
    coordinate_display["Latitude"] = coordinate_display["Latitude"].map(lambda x: f"{x:.6f}")
    coordinate_display["Longitude"] = coordinate_display["Longitude"].map(lambda x: f"{x:.6f}")
    st.dataframe(coordinate_display, use_container_width=True, hide_index=True)
    st.download_button(
        "Download factory coordinates (CSV)",
        data=factory_locations.to_csv(index=False).encode("utf-8-sig"),
        file_name="candyprofit_factory_coordinates.csv",
        mime="text/csv",
        use_container_width=True
    )

st.subheader("Product–Factory Correlation")
factory_filter = st.selectbox(
    "Filter by factory",
    options=["All factories"] + factory_locations["Factory"].tolist(),
    key="factory_mapping_filter"
)
division_factory_filter = st.selectbox(
    "Filter by division",
    options=["All divisions"] + sorted(product_factory_mapping["Division"].unique().tolist()),
    key="division_factory_mapping_filter"
)

mapping_view = product_factory_mapping.copy()
if factory_filter != "All factories":
    mapping_view = mapping_view[mapping_view["Factory"] == factory_filter]
if division_factory_filter != "All divisions":
    mapping_view = mapping_view[mapping_view["Division"] == division_factory_filter]

# Add actual measures from the currently filtered transaction data where product
# names match the supplied reference mapping. The reference assignment itself
# remains unchanged by dashboard filters.
current_product_metrics = (
    filtered_data.groupby(["Product Name", "Division"], as_index=False)
    .agg(
        Filtered_Revenue=("Sales", "sum"),
        Filtered_Gross_Profit=("Gross Profit", "sum"),
        Filtered_Units=("Units", "sum")
    )
)
mapping_view = mapping_view.merge(
    current_product_metrics,
    on=["Product Name", "Division"],
    how="left"
)
for metric_column in ["Filtered_Revenue", "Filtered_Gross_Profit", "Filtered_Units"]:
    mapping_view[metric_column] = mapping_view[metric_column].fillna(0)

mapping_display = mapping_view.rename(columns={
    "Filtered_Revenue": "Revenue (current filters)",
    "Filtered_Gross_Profit": "Gross profit (current filters)",
    "Filtered_Units": "Units (current filters)"
}).copy()
if not mapping_display.empty:
    mapping_display["Revenue (current filters)"] = mapping_display["Revenue (current filters)"].map(lambda x: f"${x:,.2f}")
    mapping_display["Gross profit (current filters)"] = mapping_display["Gross profit (current filters)"].map(lambda x: f"${x:,.2f}")
    mapping_display["Units (current filters)"] = mapping_display["Units (current filters)"].map(lambda x: f"{x:,.0f}")
    st.dataframe(mapping_display, use_container_width=True, hide_index=True)
else:
    st.info("No product-factory mappings match the selected filters.")

st.download_button(
    "Download product–factory mapping (CSV)",
    data=mapping_view.to_csv(index=False).encode("utf-8-sig"),
    file_name="candyprofit_product_factory_mapping.csv",
    mime="text/csv",
    use_container_width=True
)
st.caption(
    "Revenue, gross profit and units reflect the current dashboard transaction filters. "
    "A zero value means no matching transactions are present in the current selection; "
    "it does not mean the product is not assigned to that factory."
)


# ============================================================
# 14. DATA QUALITY AND INTERPRETATION NOTE
# ============================================================

with st.expander("Data quality and interpretation notes"):
    st.write(
        "- The dashboard uses the validated analysis-ready dataset; "
        "the original CSV is not modified."
    )
    st.write(
        "- Date filtering uses Order Date. Shipping duration is not presented "
        "as a delivery-performance KPI because the source dates previously "
        "showed unusually long order-to-ship intervals that require separate "
        "investigation."
    )
    st.write(
        "- All contribution percentages and Pareto groups are recalculated "
        "within the current filter selection."
    )
    st.write(
        "- Margin volatility is calculated as the sample standard deviation "
        "of monthly gross margin for each product."
    )


# ============================================================
# 15. FOOTER
# ============================================================

st.divider()
st.caption(
    "CandyProfit Analytics | Nassau Candy Distributor | Unified Mentor Internship Project | "
    "Use the sidebar filters, product ranking selector and drill-down to explore the data."
)
