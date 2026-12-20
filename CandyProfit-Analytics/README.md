# CandyProfit Analytics

A Python and Streamlit project for the Unified Mentor Nassau Candy Distributor assignment.

## Project structure

- `app.py` — Streamlit dashboard entry point
- `data/` — source CSV dataset
- `modules/data_cleaning.py` — data loading and validation
- `outputs/` — generated validation output
- `reports/` — executive summary deliverables
- `research/` — research paper and project documentation

## Setup in VS Code (Windows PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run data validation

```powershell
python modules/data_cleaning.py
```

## Run the dashboard

```powershell
streamlit run app.py
```

The original CSV is kept unchanged. Validation flags are added to a separate working copy.
