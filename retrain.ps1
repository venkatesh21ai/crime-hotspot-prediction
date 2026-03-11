$ErrorActionPreference = "Stop"

if (!(Test-Path .venv\Scripts\python.exe)) {
  throw "Virtual environment missing. Run .\\setup.ps1 first."
}

& .\.venv\Scripts\python.exe scripts\generate_synthetic_data.py --rows 50000
& .\.venv\Scripts\python.exe scripts\train_model.py

Write-Host "Data and model artifacts refreshed."
