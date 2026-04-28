# Final Submission Checklist

## Include in Report

- Title page
- Abstract
- Introduction
- Problem statement
- Objectives
- Literature survey
- Proposed system
- System architecture
- Dataset description
- Methodology
- Machine learning model details
- Implementation details
- Results and analysis
- Screenshots
- Performance metrics
- Limitations
- Future scope
- Conclusion
- References
- Appendix with code overview

## Include in Project Submission Folder

- `backend/`
- `frontend/`
- `scripts/`
- `data/`
- `artifacts/reports/`
- `requirements.txt`
- `README.md`
- `setup.ps1`
- `run_app.ps1`
- `retrain.ps1`
- `Dockerfile`
- `docker-compose.yml`
- `submission_package/`

## Avoid Including If Upload Size Is Limited

- `.venv/`
- `__pycache__/`
- `.git/`
- Very large generated model files if the portal has upload limits

## If Model File Is Too Large

The model file is located at:

```text
artifacts/models/hotspot_model.joblib
```

If upload size is restricted, mention that the model can be regenerated using:

```powershell
.\retrain.ps1
```

## Recommended Demo Flow

1. Start the app using `run_app.ps1`.
2. Open `http://127.0.0.1:8000`.
3. Show dashboard KPIs.
4. Demonstrate city/area prediction using a city name.
5. Show hotspot map and marker update.
6. Show analytics charts.
7. Show forecasting summary.
8. Open the Chart section and show test screenshots, result analysis, and performance metrics.
