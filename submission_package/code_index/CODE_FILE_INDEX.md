# Code File Index

## Backend Files

| File | Purpose |
|---|---|
| `backend/app/main.py` | FastAPI application entry point. Mounts static files, loads model/data at startup, and serves dashboard pages. |
| `backend/app/core/config.py` | Defines project paths for dataset, model, report, and geocode cache. |
| `backend/app/models/schemas.py` | Defines request and response schemas for prediction APIs using Pydantic. |
| `backend/app/routes/api.py` | Contains all REST API endpoints for health check, prediction, hotspots, insights, forecast, crime records, and geocoding. |
| `backend/app/services/data_service.py` | Loads datasets, calculates dashboard analytics, generates hotspot summaries, and computes forecasting summaries. |
| `backend/app/services/model_service.py` | Loads the trained model artifact and performs hotspot prediction. |
| `backend/app/services/geocode_service.py` | Resolves India city/area names to latitude and longitude using geocoding and cache. |

## Frontend Files

| File | Purpose |
|---|---|
| `frontend/templates/index.html` | Main dashboard UI containing map, prediction form, analytics, forecasting summary, and chart section. |
| `frontend/static/styles.css` | Main dashboard styling, layout, cards, tables, forecast section, and chart section. |
| `frontend/static/app.js` | Main frontend logic for API calls, map rendering, prediction form, Chart.js charts, forecast summary, and chart toggle section. |
| `frontend/templates/forecast.html` | Standalone forecast dashboard page retained as optional additional page. |
| `frontend/static/forecast.css` | Styling for the standalone forecast dashboard. |
| `frontend/static/forecast.js` | Script for standalone forecast dashboard. |

## Machine Learning Scripts

| File | Purpose |
|---|---|
| `scripts/generate_synthetic_data.py` | Generates the synthetic crime incident dataset. |
| `scripts/train_model.py` | Trains the Random Forest model, saves model artifact, and writes model evaluation report. |

## Configuration and Run Files

| File | Purpose |
|---|---|
| `requirements.txt` | Python package dependencies. |
| `setup.ps1` | One-time setup for virtual environment, dependencies, dataset generation, and model training. |
| `retrain.ps1` | Regenerates dataset and retrains model. |
| `run_app.ps1` | Runs the FastAPI application locally. |
| `Dockerfile` | Docker image build instructions. |
| `docker-compose.yml` | Docker Compose service configuration. |

## Data and Artifact Files

| File | Purpose |
|---|---|
| `data/raw/crime_incidents_synthetic.csv` | Generated raw synthetic crime data. |
| `data/processed/crime_incidents_processed.csv` | Processed dataset used for analytics and training. |
| `artifacts/models/hotspot_model.joblib` | Saved trained Random Forest model. |
| `artifacts/reports/model_report.json` | Evaluation report containing accuracy, ROC-AUC, and classification metrics. |
| `artifacts/reports/geocode_cache.json` | Cached geocoding results. |
