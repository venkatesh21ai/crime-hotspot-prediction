param(
  [string]$Python = ""
)

$ErrorActionPreference = "Stop"

if ([string]::IsNullOrWhiteSpace($Python)) {
  if (Get-Command python -ErrorAction SilentlyContinue) {
    $Python = "python"
  } elseif (Get-Command py -ErrorAction SilentlyContinue) {
    $Python = "py"
  } else {
    throw "Python not found. Install Python 3.11+ and retry."
  }
}

Write-Host "[1/4] Creating virtual environment..."
& $Python -m venv .venv

Write-Host "[2/4] Installing dependencies..."
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt

Write-Host "[3/4] Generating synthetic dataset..."
& .\.venv\Scripts\python.exe scripts\generate_synthetic_data.py --rows 50000

Write-Host "[4/4] Training model..."
& .\.venv\Scripts\python.exe scripts\train_model.py

Write-Host "Setup complete. Run app with: .\\run_app.ps1"
