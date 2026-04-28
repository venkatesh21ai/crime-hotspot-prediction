# Appendix: Important Code Snippets and Explanation

## Application Entry Point

File: `backend/app/main.py`

Purpose:
- Creates FastAPI application
- Mounts static frontend files
- Loads trained model, dataset, report, and geocoder during startup
- Serves the main dashboard route `/`
- Serves the optional forecast page route `/forecast`

## API Routes

File: `backend/app/routes/api.py`

Important endpoints:

```text
POST /api/predict
```

Used for hotspot prediction. Accepts location name or latitude/longitude, crime type, time, weather, and population density.

```text
GET /api/insights
```

Returns dashboard KPIs, crime type counts, zone risk, hourly pattern, and model training report.

```text
GET /api/forecast/overview
```

Returns forecast summary and projected zone ranking.

## Data Service

File: `backend/app/services/data_service.py`

Purpose:
- Reads processed crime dataset
- Computes hotspot grid points
- Computes dashboard analytics
- Resolves local city/zone names
- Generates forecast summaries and zone rankings

## Model Service

File: `backend/app/services/model_service.py`

Purpose:
- Loads `hotspot_model.joblib`
- Converts API input into model-ready DataFrame
- Predicts hotspot probability
- Returns prediction class and severity band

## Training Script

File: `scripts/train_model.py`

Purpose:
- Reads synthetic dataset
- Adds time features
- Defines preprocessing pipeline
- Trains Random Forest classifier
- Evaluates with accuracy, ROC-AUC, classification report
- Saves model and report artifacts

## Data Generation Script

File: `scripts/generate_synthetic_data.py`

Purpose:
- Simulates realistic crime records
- Uses hotspot centers and contextual risk factors
- Generates risk score and hotspot label
- Saves the synthetic dataset as CSV

## Frontend Logic

File: `frontend/static/app.js`

Purpose:
- Fetches dashboard data from backend APIs
- Renders Leaflet map markers
- Handles prediction form submission
- Renders Chart.js charts
- Handles collapsible `Chart` section
- Renders result analysis and performance metrics charts
