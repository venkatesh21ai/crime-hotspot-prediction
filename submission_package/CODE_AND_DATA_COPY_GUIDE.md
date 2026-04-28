# Code Copy Export

This file is a copy-friendly index for the project source code. The full runnable files are already present in the workspace.

## Important Source Files to Copy

```text
backend/app/main.py
backend/app/core/config.py
backend/app/models/schemas.py
backend/app/routes/api.py
backend/app/services/data_service.py
backend/app/services/geocode_service.py
backend/app/services/model_service.py
frontend/templates/index.html
frontend/static/styles.css
frontend/static/app.js
scripts/generate_synthetic_data.py
scripts/train_model.py
requirements.txt
setup.ps1
run_app.ps1
retrain.ps1
Dockerfile
docker-compose.yml
```

## Full Dataset and Model Files

These are too large to paste into chat safely, but they are available in the project folder:

```text
data/raw/crime_incidents_synthetic.csv
data/processed/crime_incidents_processed.csv
artifacts/models/hotspot_model.joblib
artifacts/reports/model_report.json
```

## How to Open the Code Quickly

Use VS Code or any editor:

```powershell
cd "C:\Users\venka\OneDrive\Desktop\ai crime"
code .
```

## How to Copy Dataset Path

Raw dataset:

```text
C:\Users\venka\OneDrive\Desktop\ai crime\data\raw\crime_incidents_synthetic.csv
```

Processed dataset:

```text
C:\Users\venka\OneDrive\Desktop\ai crime\data\processed\crime_incidents_processed.csv
```

Model artifact:

```text
C:\Users\venka\OneDrive\Desktop\ai crime\artifacts\models\hotspot_model.joblib
```

## Dataset Regeneration

If the model or dataset is too large for upload, regenerate it with:

```powershell
.\retrain.ps1
```
