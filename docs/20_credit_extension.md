# 20-Credit Extension Module

This extension is a separate FastAPI application that sits beside the current Tamil Nadu search demo.

## What it adds
- Monthly district-wise operational monitoring
- 5 classification models for high-risk month detection
- Isolation Forest anomaly monitoring for unusual district-month patterns
- Three-month operational forecast for each district
- District map, monthly charts, and model leaderboard
- Official monthly CSV upload for exact month result tables
- Upload-ready CSV template for later departmental or SCRB/CCTNS monthly files

## Files
- `backend/app_20credit/main.py`
- `backend/app_20credit/routes/research_api.py`
- `backend/app_20credit/services/research_data_service.py`
- `backend/app_20credit/services/research_model_service.py`
- `frontend/templates/research.html`
- `frontend/static/research.css`
- `frontend/static/research.js`
- `run_20credit_extension.ps1`
- `scripts/train_20credit_models.py`
- `data/monthly_real/official_month_upload_template.csv`

## Run
```powershell
.\run_20credit_extension.ps1
```

Open:
- `http://127.0.0.1:8010`

## Models included
1. Logistic Regression
2. Random Forest
3. Extra Trees
4. Gradient Boosting
5. Hist Gradient Boosting
6. Isolation Forest (anomaly monitoring)

## Exact month workflow
1. Open the research extension.
2. Use the year and month selectors for the district you want to inspect.
3. If you have an official monthly CSV, upload it in the `Official Monthly Data Upload` section.
4. The `Exact Month Crime Table` will switch to the uploaded official rows for that month.

## CSV notes
- The upload feature currently supports CSV files.
- Use `data/monthly_real/official_month_upload_template.csv` as the expected column format.
- This keeps the original demo app unchanged while letting the 20-credit module show real-month operational data.

## Existing app safety
The original app entry point and files were not changed. It remains available through the existing `run_app.ps1` workflow.
