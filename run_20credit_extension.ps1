$ErrorActionPreference = "Stop"

if (!(Test-Path .venv\Scripts\python.exe)) {
  throw "Virtual environment missing. Run .\\setup.ps1 first."
}

& .\.venv\Scripts\python.exe -m uvicorn backend.app_20credit.main:app --reload --host 127.0.0.1 --port 8010
