# AI-Driven Crime Hotspot Prediction (MSc AI&DS Final Semester Project)

A complete end-to-end project for **crime hotspot prediction** with:
- Synthetic crime data generation (no external dataset required)
- ML training pipeline (Random Forest classification)
- FastAPI backend for prediction and analytics
- Professional frontend dashboard (map + charts + KPI cards)
- Dockerized deployment

## 1) Project Structure

```text
ai crime/
  backend/
    app/
      core/config.py
      models/schemas.py
      routes/api.py
      services/data_service.py
      services/model_service.py
      main.py
  data/
    raw/
    processed/
  artifacts/
    models/
    reports/
  scripts/
    generate_synthetic_data.py
    train_model.py
  frontend/
    templates/index.html
    static/styles.css
    static/app.js
  tests/
  requirements.txt
  setup.ps1
  retrain.ps1
  run_app.ps1
  Dockerfile
  docker-compose.yml
```

## 2) Technical Stack

- Python 3.11+
- FastAPI + Uvicorn
- Scikit-learn (RandomForestClassifier)
- Pandas + NumPy
- Leaflet.js + Chart.js frontend
- Docker / Docker Compose

## 3) Local Setup (Windows PowerShell)

### Prerequisites
- Install Python 3.11+
- Ensure `python` is available in PATH

### One-time setup
```powershell
.\setup.ps1
```

This will:
1. Create virtual environment
2. Install dependencies
3. Generate 50,000 synthetic crime records
4. Train and save model artifacts

### Run application
```powershell
.\run_app.ps1
```

Open: <http://127.0.0.1:8000>

## 4) Docker Run (No local Python needed)

```powershell
docker compose up --build
```

Open: <http://127.0.0.1:8000>

## 5) API Endpoints

- `GET /api/health`
- `POST /api/predict`
- `GET /api/hotspots?top_n=80`
- `GET /api/insights`
- `GET /api/crimes?crime_type=Theft&limit=500`

## 6) Model Pipeline

- Synthetic data includes:
  - geolocation (`latitude`, `longitude`)
  - temporal signals (`hour`, `day_of_week`, `month`)
  - contextual signals (`crime_type`, `weather`, `population_density`)
- Label: `hotspot_label` (binary)
- Metrics stored in: `artifacts/reports/model_report.json`

## 7) Suggested Dissertation Sections

1. Problem Definition and Motivation
2. Literature Survey (Hotspot prediction, spatio-temporal ML)
3. Data Engineering (Synthetic design strategy)
4. Feature Engineering
5. Model Building and Evaluation
6. API and Dashboard Architecture
7. Results and Discussion
8. Limitations and Future Work

## 8) Extension Ideas (for higher marks)

- Add LSTM/Temporal Fusion model for sequence prediction
- Integrate real open data (city police portals)
- Add geohash clustering and heatmap layers
- Implement anomaly alerts and weekly forecast API
- Add user authentication and role-based access

## 9) Notes

- This project intentionally uses synthetic data so you can submit a complete system without data collection blockers.
- You can retrain anytime using:

```powershell
.\retrain.ps1
```

## 10) India-Wide City Prediction

- Prediction now accepts `location_name` (city/area text) without latitude/longitude.
- For locations outside the synthetic dataset, backend uses OpenStreetMap Nominatim geocoding restricted to India.
- If internet is unavailable, built-in city fallback + manual latitude/longitude still work.

## 11) Forecasting Dashboard

- Open the separate forecasting workspace at http://127.0.0.1:8000/forecast`r
- Use it for 7/14/21/30 day outlooks, projected hotspot rates, and zone ranking for resource planning.

