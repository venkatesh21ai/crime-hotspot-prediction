from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[3]
DATA_PATH = BASE_DIR / "data" / "processed" / "crime_incidents_processed.csv"
MODEL_PATH = BASE_DIR / "artifacts" / "models" / "hotspot_model.joblib"
REPORT_PATH = BASE_DIR / "artifacts" / "reports" / "model_report.json"
GEOCODE_CACHE_PATH = BASE_DIR / "artifacts" / "reports" / "geocode_cache.json"
