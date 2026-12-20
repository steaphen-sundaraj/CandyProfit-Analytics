# 🍬 CandyProfit Analytics
## Product Line Profitability & Margin Performance Analysis

**A Python-based business analytics project for Nassau Candy Distributor.**

CandyProfit Analytics transforms transaction-level sales data into meaningful business insights. It focuses on product profitability, gross margins, revenue contribution, cost analysis, Pareto analysis and geographic sales performance through an interactive Streamlit dashboard.

## 🎯 Project Overview

The main purpose of this project is to understand how different products contribute to the company's overall revenue and profitability.

Instead of looking only at total sales, this project examines product costs, gross profit, margin percentages and sales concentration to identify the products that contribute most to business performance.

## 📊 Project Highlights

| Business Metric | Result |
|---|---:|
| Total Revenue | $141,783.63 |
| Total Gross Profit | $93,442.80 |
| Gross Margin | 65.91% |
| Products Analysed | 15 |
| Revenue from Top 5 Products | 92.88% |
| Gross Profit from Top 5 Products | 95.06% |

*Figures are based on the generated project analysis outputs.*

## 🎯 Project Objectives

- Clean and validate the original sales dataset.
- Analyse product-wise sales and profitability.
- Calculate gross profit and gross-margin percentages.
- Identify high-performing and low-performing products.
- Perform revenue and gross-profit Pareto analysis.
- Examine cost and sales relationships.
- Analyse monthly and yearly performance.
- Understand geographic sales distribution.
- Build an interactive dashboard for business reporting.

## 🛠️ Technologies Used

- **Python:** Main programming language.
- **Pandas:** Data cleaning and analysis.
- **NumPy:** Numerical calculations.
- **Streamlit:** Interactive dashboard development.
- **Matplotlib:** Data visualisation.
- **Plotly:** Visualisation dependency.

## 🔍 Analysis Performed

### 1. Data Cleaning and Validation

Prepared the original dataset by checking missing values, data types, dates and required columns. Separate validated and analysis-ready datasets are generated to support reliable analysis.

### 2. Product Profitability Analysis

Calculated:

- Total sales
- Total units sold
- Total cost
- Gross profit
- Gross-margin percentage
- Profit per unit
- Revenue contribution
- Profit contribution
- Product rankings

### 3. Pareto Analysis

Used the Pareto principle to understand how much of the business result comes from a small number of products.

The analysis shows that five products contribute approximately 92.88% of revenue and 95.06% of gross profit.

### 4. Cost and Sales Analysis

Examined the relationship between product sales and costs to understand their effect on profitability.

### 5. Time-Based Analysis

Included date-quality checks, yearly sales analysis, monthly margin analysis and margin-volatility calculations.

### 6. Geographic Analysis

Analysed sales and profitability across countries, regions, states and cities.

The geographic summary covers two countries, seven regions, 59 state/province jurisdictions and 616 cities.

## 📈 Visual Analysis

### Gross Profit Pareto Analysis

![Gross Profit Pareto](CandyProfit-Analytics/outputs/pareto_chart.png)

### Revenue Pareto Analysis

![Revenue Pareto](CandyProfit-Analytics/outputs/revenue_pareto_chart.png)

## 💻 Interactive Streamlit Dashboard

The Streamlit dashboard brings the different analyses together in one application.

**Dashboard features include:**

- Business performance KPI metrics.
- Product profitability comparisons.
- Product ranking and drill-down analysis.
- Revenue and gross-profit analysis.
- Pareto visualisations.
- Division performance comparisons.
- Cost and margin analysis.
- Geographic performance analysis.
- Factory locations and product-factory mapping.
- Interactive filters for exploring business data.
- Downloadable analysis results.

### Dashboard Preview

Add your latest dashboard screenshot here after saving it inside the repository.

Example:

`![CandyProfit Analytics Dashboard](screenshots/dashboard.png)`

## 📁 Project Structure

```text
CandyProfit-Analytics/
│
├── app.py
├── requirements.txt
├── README.md
│
├── data/
│   └── Nassau Candy Distributor.csv
│
├── modules/
│   ├── data_cleaning.py
│   ├── profitability.py
│   ├── pareto_analysis.py
│   ├── revenue_pareto_analysis.py
│   ├── cost_sales_analysis.py
│   ├── date_quality_analysis.py
│   └── geographic_analysis.py
│
├── outputs/
│   ├── Validated datasets
│   ├── Profitability analysis
│   ├── Pareto analysis
│   ├── Geographic analysis
│   ├── Cost analysis
│   └── Visualisation charts
│
├── reports/
│   └── executive_summary.md
│
└── research/
    └── project_report.md
```

## 🚀 How to Run the Project

### Step 1: Clone the repository

```bash
git clone https://github.com/steaphen-sundaraj/CandyProfit-Analytics.git
```

### Step 2: Open the project folder

```bash
cd CandyProfit-Analytics/CandyProfit-Analytics
```

### Step 3: Create a virtual environment

```bash
python -m venv .venv
```

### Step 4: Activate the environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 5: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Run the dashboard

```bash
streamlit run app.py
```

Open the local URL displayed in the terminal to explore the dashboard.

## 🌐 Deployment

The project can be deployed using Streamlit Community Cloud.

1. Sign in using your GitHub account.
2. Select the CandyProfit Analytics repository.
3. Choose the `main` branch.
4. Select the correct `app.py` file path.
5. Deploy the application.

**Live Dashboard:** Add the public Streamlit application URL here after deployment.

## 💡 Key Business Insights

1. A small group of products contributes most of the company's revenue and gross profit.
2. Revenue performance and profitability should be evaluated separately.
3. Product margins help identify products that generate stronger returns.
4. Geographic analysis helps identify important sales markets.
5. Interactive reporting makes it easier to explore business performance and support data-driven decisions.

## 📌 Project Conclusion

CandyProfit Analytics demonstrates how Python and business intelligence techniques can be used to convert raw sales data into useful business information.

By combining data cleaning, profitability calculations, Pareto analysis, cost analysis and geographic analysis, the project provides a structured way to understand product performance.

The interactive Streamlit dashboard makes the findings easier to explore and communicate.

## 👨‍💻 Author

**Steaphen Sundaraj**
## ## 🚀 Live Interactive Dashboard

Explore the deployed CandyProfit Analytics dashboard:

**[Open Live Dashboard](https://candyprofit-analytics-givnwzr4jkyceyzkfgwsu3.streamlit.app/)**

Built using Python, Streamlit, Pandas and Plotly to analyse product profitability, gross margins, revenue performance and business insights.

**Project:** CandyProfit Analytics

**GitHub:** https://github.com/steaphen-sundaraj/CandyProfit-Analytics