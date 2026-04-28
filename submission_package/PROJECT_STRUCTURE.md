# Project Structure

```text
ai crime/
  backend/
    app/
      core/
        config.py                 # Project paths for data, model, reports, geocode cache
      models/
        schemas.py                # Pydantic request/response schemas
      routes/
        api.py                    # REST API endpoints for dashboard, prediction, forecast
      services/
        data_service.py           # Dataset loading, analytics, forecasting helpers
        geocode_service.py        # India city geocoding and cache service
        model_service.py          # Model loading and prediction service
      main.py                     # FastAPI app entry point and page routes

  frontend/
    templates/
      index.html                  # Main dashboard UI
      forecast.html               # Optional standalone forecast page
    static/
      app.js                      # Dashboard frontend logic and Chart.js rendering
      styles.css                  # Main dashboard styling
      forecast.js                 # Standalone forecast page script
      forecast.css                # Standalone forecast page styling
      screenshots/                # Report/demo screenshot SVG assets

  scripts/
    generate_synthetic_data.py    # Synthetic crime dataset generator
    train_model.py                # Training and model evaluation script

  data/
    raw/
      crime_incidents_synthetic.csv
    processed/
      crime_incidents_processed.csv

  artifacts/
    models/
      hotspot_model.joblib        # Trained machine learning model
    reports/
      model_report.json           # Accuracy, ROC-AUC, classification report
      geocode_cache.json          # Cached city geocode results

  docs/
    PROJECT_REPORT_TEMPLATE.md
    PRESENTATION_GUIDE.md

  tests/
    test_api_smoke.py             # Basic API smoke test

  requirements.txt                # Python dependencies
  setup.ps1                       # One-time setup script
  retrain.ps1                     # Regenerate data and retrain model
  run_app.ps1                     # Run FastAPI app locally
  Dockerfile                      # Docker deployment file
  docker-compose.yml              # Docker Compose deployment
```
