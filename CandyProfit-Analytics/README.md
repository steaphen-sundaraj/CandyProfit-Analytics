# Product Line Profitability & Margin Performance Analysis

A Python and Streamlit-based business intelligence project developed for the Unified Mentor internship assignment using the Nassau Candy Distributor dataset.

## Project Overview

This project analyses product profitability, gross margins, division performance, cost patterns, Pareto contributions and geographic sales distribution. It includes an interactive Streamlit dashboard to explore the results and support data-driven business decisions.

## Project Structure

- `app.py` — Streamlit dashboard entry point
- `data/` — Source CSV dataset
- `modules/data_cleaning.py` — Data loading, cleaning and validation
- `outputs/` — Generated analysis and validation outputs
- `reports/` — Executive summary and project reports
- `research/` — Research paper and project documentation
- `requirements.txt` — Required Python libraries

## Setup in VS Code (Windows PowerShell)

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

Upgrade pip:

```powershell
python -m pip install --upgrade pip
```

Install project dependencies:

```powershell
python -m pip install -r requirements.txt
```

## Run Data Validation

```powershell
python modules/data_cleaning.py
```

## Run the Streamlit Dashboard

```powershell
python -m streamlit run app.py
```

## Main Analysis Areas

- Exploratory Data Analysis (EDA)
- Product-level profitability analysis
- Gross margin and profit-per-unit analysis
- Division performance comparison
- Revenue and gross profit Pareto analysis
- Cost and margin diagnostics
- Geographic sales analysis
- Factory reference mapping
- Interactive dashboard and data filtering

## Project Objective

The main objective is to understand which products and divisions contribute most to profitability, identify areas that may require cost or margin review, and present useful business insights through an interactive dashboard.

**Organization:** Nassau Candy Distributor

**Internship:** Unified Mentor