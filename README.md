# Product Line Profitability & Margin Performance Analysis

### A Python-Based Business Analytics Project Using the Nassau Candy Distributor Dataset

This project analyses product-level sales, costs, gross profit and profit margins using the Nassau Candy Distributor dataset. It aims to understand how individual products contribute to overall business performance and identify opportunities for better profitability management.

The project combines data cleaning, exploratory data analysis, profitability calculations, Pareto analysis, cost analysis and geographic analysis through an interactive Streamlit dashboard.

**Project Repository:** [Product Line Profitability & Margin Performance Analysis](https://github.com/steaphen-sundaraj/Product-Line-Profitability-Margin-Performance-Analysis)

---

## 1. Project Overview

The main objective of this project is to evaluate the profitability and margin performance of products sold by Nassau Candy Distributor.

Rather than focusing only on total sales, the analysis examines revenue, costs, gross profit, gross-margin percentages and product contributions. It also studies sales performance across different divisions, time periods and geographical locations.

The findings are presented through an interactive dashboard to make business performance easier to understand.

## 2. Project Highlights

| Business Metric | Result |
|---|---:|
| Total Revenue | $141,783.63 |
| Total Gross Profit | $93,442.80 |
| Overall Gross Margin | 65.91% |
| Products Analysed | 15 |
| Revenue Contribution from Top 5 Products | 92.88% |
| Gross Profit Contribution from Top 5 Products | 95.06% |

*Figures are based on the generated project analysis outputs.*

## 3. Project Objectives

- Clean and validate the original sales dataset.
- Analyse product-wise sales and profitability.
- Calculate gross profit and gross-margin percentages.
- Identify high-performing and low-performing products.
- Perform revenue and gross-profit Pareto analysis.
- Examine the relationship between sales, costs and profitability.
- Analyse monthly and yearly performance.
- Evaluate geographic sales distribution.
- Develop an interactive dashboard for business reporting.

## 4. Technologies Used

- **Python:** Main programming language.
- **Pandas:** Data cleaning, transformation and analysis.
- **NumPy:** Numerical calculations.
- **Streamlit:** Interactive dashboard development.
- **Matplotlib:** Data visualisation.
- **Plotly:** Interactive visualisations where used by the application.

## 5. Analysis and Methodology

### 5.1 Data Cleaning and Validation

The original dataset was examined for missing values, incorrect data types, inconsistent values and date-related issues.

Corrections were made only when they could be verified. The analysis-ready dataset was prepared for subsequent profitability and geographic analysis.

### 5.2 Product Profitability Analysis

Product-level performance was evaluated using:

- Total sales revenue
- Total units sold
- Total cost
- Gross profit
- Gross-margin percentage
- Profit per unit
- Revenue contribution
- Gross-profit contribution
- Product rankings

### 5.3 Pareto Analysis

Revenue and gross-profit Pareto analysis were performed to identify the products contributing most to overall business performance.

The results indicate that the top five products contribute approximately 92.88% of total revenue and 95.06% of total gross profit.

### 5.4 Cost and Sales Analysis

The analysis examines the relationship between product sales and costs to understand how costs influence gross profit and margin performance.

### 5.5 Time-Based Analysis

Date-related and time-based analysis includes:

- Date-quality checks
- Monthly margin analysis
- Yearly sales analysis
- Margin-volatility calculations

### 5.6 Geographic Analysis

Sales and profitability were examined across countries, regions, states or provinces and cities.

The geographic analysis covers:

- 2 countries
- 7 country-region combinations
- 59 state/province jurisdictions
- 616 cities

## 6. Visual Analysis

### Gross Profit Pareto Analysis

![Gross Profit Pareto](outputs/pareto_chart.png)

### Revenue Pareto Analysis

![Revenue Pareto](outputs/revenue_pareto_chart.png)

*These images require the corresponding chart files to be present at the specified repository paths.*

## 7. Interactive Streamlit Dashboard

The project includes an interactive Streamlit dashboard that brings the different analytical components together.

**Dashboard features:**

- Business performance KPI cards.
- Product profitability comparisons.
- Product rankings and detailed analysis.
- Revenue and gross-profit analysis.
- Revenue and gross-profit Pareto charts.
- Division performance comparisons.
- Cost and margin analysis.
- Geographic performance analysis.
- Factory locations and product-factory mapping.
- Interactive filters for exploring business data.
- Downloadable analysis results.

### Live Dashboard

[Open the Product Line Profitability & Margin Performance Dashboard](https://candyprofit-margin-analysis.streamlit.app/)

## 8. Project Structure

```text
Product-Line-Profitability-Margin-Performance-Analysis/
│
├── .devcontainer/
├── data/
├── modules/
├── outputs/
├── reports/
├── research/
├── app.py
├── README.md
├── requirements.txt
└── .gitignore
```

*This is a simplified project structure. Refer to the repository for the complete list of files and folders.*
## 9. How to Run the Project

### Step 1: Clone the repository

```bash
git clone https://github.com/steaphen-sundaraj/Product-Line-Profitability-Margin-Performance-Analysis.git
```

### Step 2: Open the project directory

```bash
cd "Product-Line-Profitability-Margin-Performance-Analysis"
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

Open the local URL displayed in the terminal to access the dashboard.

## 10. Key Business Insights

1. A small group of products contributes a significant share of total revenue and gross profit.
2. Revenue performance and profitability should be evaluated separately.
3. Gross-margin analysis helps identify products generating stronger returns.
4. Geographic analysis helps understand important sales markets.
5. Interactive dashboards make business information easier to explore and communicate.

## 11. Project Conclusion

The **Product Line Profitability & Margin Performance Analysis** project demonstrates how Python-based data analytics can transform raw sales transactions into meaningful business insights.

By combining data cleaning, profitability calculations, Pareto analysis, cost analysis and geographic analysis, the project provides a structured understanding of product performance.

The interactive Streamlit dashboard presents these findings in an accessible format and supports data-driven business decision-making.

## 12. Author

**Steaphen Sundaraj**

GitHub: [steaphen-sundaraj](https://github.com/steaphen-sundaraj)

---

**Project Repository:** [Product Line Profitability & Margin Performance Analysis](https://github.com/steaphen-sundaraj/Product-Line-Profitability-Margin-Performance-Analysis)

**Live Dashboard:** [Product Line Profitability & Margin Performance Analysis](https://candyprofit-margin-analysis.streamlit.app/)


