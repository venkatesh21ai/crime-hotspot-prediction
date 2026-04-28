# Full Source Code Export

Copy-friendly export of the important runnable project source files.

## requirements.txt

`$lang
fastapi==0.116.1
uvicorn==0.35.0
jinja2==3.1.6
pandas==2.3.2
numpy==2.2.6
scikit-learn==1.7.1
joblib==1.5.2
pydantic==2.11.7
python-dateutil==2.9.0.post0
pytest==8.4.1

```

## setup.ps1

`$lang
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

```

## run_app.ps1

`$lang
$ErrorActionPreference = "Stop"

if (!(Test-Path .venv\Scripts\python.exe)) {
  throw "Virtual environment missing. Run .\\setup.ps1 first."
}

& .\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000

```

## retrain.ps1

`$lang
$ErrorActionPreference = "Stop"

if (!(Test-Path .venv\Scripts\python.exe)) {
  throw "Virtual environment missing. Run .\\setup.ps1 first."
}

& .\.venv\Scripts\python.exe scripts\generate_synthetic_data.py --rows 50000
& .\.venv\Scripts\python.exe scripts\train_model.py

Write-Host "Data and model artifacts refreshed."

```

## Dockerfile

`$lang
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir --upgrade pip && pip install --no-cache-dir -r requirements.txt

COPY . /app

RUN python scripts/generate_synthetic_data.py --rows 50000 && python scripts/train_model.py

EXPOSE 8000

CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]

```

## docker-compose.yml

`$lang
services:
  crime-hotspot-app:
    build: .
    container_name: crime-hotspot-app
    ports:
      - "8000:8000"
    restart: unless-stopped

```

## backend/app/main.py

`$lang
from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from backend.app.routes.api import router as api_router
from backend.app.services.data_service import load_dataset, load_training_report
from backend.app.services.geocode_service import IndiaGeocodeService
from backend.app.services.model_service import HotspotModelService

BASE_DIR = Path(__file__).resolve().parents[2]
TEMPLATES_DIR = BASE_DIR / "frontend" / "templates"
STATIC_DIR = BASE_DIR / "frontend" / "static"

app = FastAPI(
    title="AI Crime Hotspot Prediction",
    description="MSc AI&DS final semester project with synthetic data and hotspot intelligence dashboard.",
    version="1.0.0",
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


@app.on_event("startup")
def startup_event() -> None:
    model_service = HotspotModelService()
    model_service.load()

    app.state.model_service = model_service
    app.state.df = load_dataset()
    app.state.training_report = load_training_report()
    app.state.geocoder = IndiaGeocodeService()


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/forecast", response_class=HTMLResponse)
def forecast_dashboard(request: Request):
    return templates.TemplateResponse("forecast.html", {"request": request})


app.include_router(api_router)

```

## backend/app/core/config.py

`$lang
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[3]
DATA_PATH = BASE_DIR / "data" / "processed" / "crime_incidents_processed.csv"
MODEL_PATH = BASE_DIR / "artifacts" / "models" / "hotspot_model.joblib"
REPORT_PATH = BASE_DIR / "artifacts" / "reports" / "model_report.json"
GEOCODE_CACHE_PATH = BASE_DIR / "artifacts" / "reports" / "geocode_cache.json"

```

## backend/app/models/schemas.py

`$lang
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class PredictionRequest(BaseModel):
    location_name: str | None = None
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    hour: int = Field(..., ge=0, le=23)
    day_of_week: int = Field(..., ge=0, le=6)
    month: int = Field(..., ge=1, le=12)
    crime_type: str
    weather: str
    population_density: int = Field(..., ge=0)


class PredictionResponse(BaseModel):
    hotspot_probability: float
    hotspot_prediction: int
    severity_band: str
    resolved_location: str | None = None
    resolved_latitude: float | None = None
    resolved_longitude: float | None = None


class CrimeRecord(BaseModel):
    timestamp: datetime
    latitude: float
    longitude: float
    zone: str
    crime_type: str
    severity: str
    weather: str
    population_density: int
    risk_score: float
    hotspot_label: int

```

## backend/app/routes/api.py

`$lang
from __future__ import annotations

from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from backend.app.models.schemas import PredictionRequest, PredictionResponse
from backend.app.services.data_service import (
    compute_hotspots,
    forecast_filter_options,
    forecast_incident_series,
    forecast_zone_ranking,
    location_suggestions,
    resolve_location_name,
    summary_insights,
)

router = APIRouter(prefix="/api", tags=["crime-hotspot"])


def get_df(request: Request):
    return request.app.state.df


def get_model_service(request: Request):
    return request.app.state.model_service


def get_geocoder(request: Request):
    return request.app.state.geocoder


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/locations")
def locations(q: str = Query(default=""), limit: int = Query(default=8, ge=1, le=50), df=Depends(get_df)) -> list[str]:
    return location_suggestions(df, q=q, limit=limit)


@router.get("/resolve-location")
def resolve_location(
    location_name: str = Query(..., min_length=2),
    geocoder=Depends(get_geocoder),
    df=Depends(get_df),
) -> dict[str, Any]:
    resolved = resolve_location_name(df, location_name)
    if resolved is None:
        resolved = geocoder.geocode_city(location_name)

    if resolved is None:
        raise HTTPException(status_code=404, detail=f"Could not resolve location '{location_name}'.")

    return {
        "name": str(resolved["name"]),
        "latitude": float(resolved["latitude"]),
        "longitude": float(resolved["longitude"]),
    }


@router.post("/predict", response_model=PredictionResponse)
def predict_hotspot(
    payload: PredictionRequest,
    request: Request,
    model_service=Depends(get_model_service),
    geocoder=Depends(get_geocoder),
    df=Depends(get_df),
) -> PredictionResponse:
    lat = payload.latitude
    lon = payload.longitude
    resolved_name = None

    if lat is None or lon is None:
        if not payload.location_name:
            raise HTTPException(
                status_code=422,
                detail="Provide either latitude/longitude or location_name (city/zone).",
            )

        resolved = resolve_location_name(df, payload.location_name)
        if resolved is None:
            resolved = geocoder.geocode_city(payload.location_name)

        if resolved is None:
            raise HTTPException(
                status_code=404,
                detail=(
                    f"Could not resolve location '{payload.location_name}'. "
                    "Use a valid India city/area name or enter latitude and longitude manually."
                ),
            )

        lat = float(resolved["latitude"])
        lon = float(resolved["longitude"])
        resolved_name = str(resolved["name"])

    model_payload = payload.model_dump()
    model_payload["latitude"] = lat
    model_payload["longitude"] = lon

    result = model_service.predict(model_payload)
    result["resolved_location"] = resolved_name or payload.location_name
    result["resolved_latitude"] = lat
    result["resolved_longitude"] = lon
    return PredictionResponse(**result)


@router.get("/hotspots")
def hotspots(top_n: int = Query(default=25, ge=1, le=200), df=Depends(get_df)) -> list[dict[str, Any]]:
    return compute_hotspots(df, top_n=top_n)


@router.get("/insights")
def insights(df=Depends(get_df), request: Request = None) -> dict[str, Any]:
    payload = summary_insights(df)
    payload["training"] = request.app.state.training_report if request else {}
    return payload


@router.get("/forecast/options")
def forecast_options(df=Depends(get_df)) -> dict[str, list[str]]:
    return forecast_filter_options(df)


@router.get("/forecast/overview")
def forecast_overview(
    horizon_days: int = Query(default=14, ge=3, le=30),
    zone: str | None = Query(default=None),
    crime_type: str | None = Query(default=None),
    df=Depends(get_df),
) -> dict[str, Any]:
    series = forecast_incident_series(df, horizon_days=horizon_days, zone=zone, crime_type=crime_type)
    ranking = forecast_zone_ranking(df, horizon_days=min(horizon_days, 14))
    forecast = series["forecast"]
    peak_day = max(forecast, key=lambda item: item["predicted_hotspot_rate"], default=None)
    total_projected = round(sum(item["predicted_incidents"] for item in forecast), 2) if forecast else 0.0
    avg_confidence = round(sum(item["confidence"] for item in forecast) / len(forecast), 3) if forecast else 0.0

    return {
        "series": series,
        "zone_ranking": ranking,
        "summary": {
            "peak_forecast_day": peak_day,
            "total_projected_incidents": total_projected,
            "average_confidence": avg_confidence,
        },
    }


@router.get("/crimes")
def crimes(
    start_date: datetime | None = Query(default=None),
    end_date: datetime | None = Query(default=None),
    crime_type: str | None = Query(default=None),
    limit: int = Query(default=2000, ge=10, le=20000),
    df=Depends(get_df),
) -> list[dict[str, Any]]:
    data = df

    if start_date is not None:
        data = data[data["timestamp"] >= start_date]
    if end_date is not None:
        data = data[data["timestamp"] <= end_date]
    if crime_type:
        data = data[data["crime_type"].str.lower() == crime_type.lower()]

    if data.empty:
        raise HTTPException(status_code=404, detail="No records for selected filters")

    view = data.sort_values("timestamp", ascending=False).head(limit)

    return [
        {
            "timestamp": row.timestamp.isoformat(),
            "latitude": float(row.latitude),
            "longitude": float(row.longitude),
            "zone": row.zone,
            "crime_type": row.crime_type,
            "severity": row.severity,
            "weather": row.weather,
            "population_density": int(row.population_density),
            "risk_score": float(row.risk_score),
            "hotspot_label": int(row.hotspot_label),
        }
        for row in view.itertuples()
    ]

```

## backend/app/services/data_service.py

`$lang
from __future__ import annotations

import json
from difflib import get_close_matches
from pathlib import Path
from typing import Any

import pandas as pd

from backend.app.core.config import DATA_PATH, REPORT_PATH


CITY_GAZETTEER = {
    "bengaluru": (12.9716, 77.5946),
    "bangalore": (12.9716, 77.5946),
    "chennai": (13.0827, 80.2707),
    "mumbai": (19.0760, 72.8777),
    "delhi": (28.6139, 77.2090),
    "new delhi": (28.6139, 77.2090),
    "hyderabad": (17.3850, 78.4867),
    "kolkata": (22.5726, 88.3639),
    "pune": (18.5204, 73.8567),
    "ahmedabad": (23.0225, 72.5714),
    "jaipur": (26.9124, 75.7873),
    "lucknow": (26.8467, 80.9462),
    "kochi": (9.9312, 76.2673),
    "coimbatore": (11.0168, 76.9558),
    "visakhapatnam": (17.6868, 83.2185),
}


def load_dataset(path: Path = DATA_PATH) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    return df


def load_training_report(path: Path = REPORT_PATH) -> dict[str, Any]:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def compute_hotspots(df: pd.DataFrame, top_n: int = 25) -> list[dict[str, Any]]:
    grouped = (
        df.assign(grid_lat=df["latitude"].round(3), grid_lon=df["longitude"].round(3))
        .groupby(["grid_lat", "grid_lon"], as_index=False)
        .agg(
            incidents=("hotspot_label", "size"),
            avg_risk=("risk_score", "mean"),
            hotspot_rate=("hotspot_label", "mean"),
        )
        .sort_values(["hotspot_rate", "incidents", "avg_risk"], ascending=False)
        .head(top_n)
    )

    return [
        {
            "latitude": float(row.grid_lat),
            "longitude": float(row.grid_lon),
            "incidents": int(row.incidents),
            "avg_risk": round(float(row.avg_risk), 4),
            "hotspot_rate": round(float(row.hotspot_rate), 4),
        }
        for row in grouped.itertuples()
    ]


def resolve_location_name(df: pd.DataFrame, location_name: str) -> dict[str, Any] | None:
    if not location_name:
        return None

    query = location_name.strip().lower()
    if not query:
        return None

    zone_centroids = (
        df.groupby("zone", as_index=False)
        .agg(latitude=("latitude", "mean"), longitude=("longitude", "mean"))
        .assign(name=lambda x: x["zone"])
    )

    city_centroids = (
        df.groupby("city", as_index=False)
        .agg(latitude=("latitude", "mean"), longitude=("longitude", "mean"))
        .assign(name=lambda x: x["city"])
        if "city" in df.columns
        else pd.DataFrame(columns=["name", "latitude", "longitude"])
    )

    combined = pd.concat(
        [
            zone_centroids[["name", "latitude", "longitude"]],
            city_centroids[["name", "latitude", "longitude"]],
        ],
        ignore_index=True,
    ).drop_duplicates(subset=["name"])

    names = combined["name"].astype(str).tolist()
    lower_map = {n.lower(): n for n in names}

    if query in lower_map:
        exact = combined[combined["name"].str.lower() == query].iloc[0]
        return {
            "name": str(exact["name"]),
            "latitude": float(exact["latitude"]),
            "longitude": float(exact["longitude"]),
        }

    contains = combined[combined["name"].str.lower().str.contains(query, regex=False)]
    if not contains.empty:
        row = contains.iloc[0]
        return {
            "name": str(row["name"]),
            "latitude": float(row["latitude"]),
            "longitude": float(row["longitude"]),
        }

    fuzzy = get_close_matches(query, list(lower_map.keys()), n=1, cutoff=0.6)
    if fuzzy:
        best_name = lower_map[fuzzy[0]]
        row = combined[combined["name"] == best_name].iloc[0]
        return {
            "name": str(row["name"]),
            "latitude": float(row["latitude"]),
            "longitude": float(row["longitude"]),
        }

    if query in CITY_GAZETTEER:
        lat, lon = CITY_GAZETTEER[query]
        return {
            "name": location_name.strip().title(),
            "latitude": float(lat),
            "longitude": float(lon),
        }

    fuzzy_city = get_close_matches(query, list(CITY_GAZETTEER.keys()), n=1, cutoff=0.75)
    if fuzzy_city:
        key = fuzzy_city[0]
        lat, lon = CITY_GAZETTEER[key]
        return {
            "name": key.title(),
            "latitude": float(lat),
            "longitude": float(lon),
        }

    return None


def location_suggestions(df: pd.DataFrame, q: str, limit: int = 8) -> list[str]:
    names = set(df["zone"].astype(str).tolist())
    if "city" in df.columns:
        names.update(df["city"].astype(str).tolist())

    names.update([c.title() for c in CITY_GAZETTEER.keys()])

    query = (q or "").strip().lower()
    all_names = sorted(names)
    if not query:
        return all_names[:limit]

    contains = [n for n in all_names if query in n.lower()]
    if contains:
        return contains[:limit]

    fuzzy = get_close_matches(query, [n.lower() for n in all_names], n=limit, cutoff=0.5)
    lower_to_original = {n.lower(): n for n in all_names}
    return [lower_to_original[x] for x in fuzzy if x in lower_to_original][:limit]


def summary_insights(df: pd.DataFrame) -> dict[str, Any]:
    total = int(len(df))
    hotspot_cases = int(df["hotspot_label"].sum())

    by_type = (
        df.groupby("crime_type", as_index=False)
        .agg(total=("crime_type", "size"), hotspot_rate=("hotspot_label", "mean"))
        .sort_values("total", ascending=False)
    )

    by_zone = (
        df.groupby("zone", as_index=False)
        .agg(total=("zone", "size"), avg_risk=("risk_score", "mean"))
        .sort_values("avg_risk", ascending=False)
    )

    by_hour = (
        df.assign(hour=df["timestamp"].dt.hour)
        .groupby("hour", as_index=False)
        .agg(total=("hour", "size"), hotspot_rate=("hotspot_label", "mean"))
    )

    return {
        "total_incidents": total,
        "hotspot_incidents": hotspot_cases,
        "hotspot_ratio": round(hotspot_cases / max(total, 1), 4),
        "top_crime_types": by_type.to_dict(orient="records"),
        "zone_risk": by_zone.to_dict(orient="records"),
        "hourly_pattern": by_hour.to_dict(orient="records"),
    }


def forecast_incident_series(
    df: pd.DataFrame,
    horizon_days: int = 14,
    zone: str | None = None,
    crime_type: str | None = None,
) -> dict[str, Any]:
    data = df.copy()

    if zone:
        data = data[data["zone"].str.lower() == zone.lower()]
    if crime_type:
        data = data[data["crime_type"].str.lower() == crime_type.lower()]

    if data.empty:
        return {
            "history": [],
            "forecast": [],
            "filters": {"zone": zone, "crime_type": crime_type, "horizon_days": horizon_days},
            "model_notes": "No records available for the selected filters.",
        }

    daily = (
        data.assign(day=data["timestamp"].dt.floor("D"))
        .groupby("day", as_index=False)
        .agg(
            incidents=("hotspot_label", "size"),
            hotspot_rate=("hotspot_label", "mean"),
            avg_risk=("risk_score", "mean"),
        )
        .sort_values("day")
    )

    full_index = pd.date_range(daily["day"].min(), daily["day"].max(), freq="D")
    daily = daily.set_index("day").reindex(full_index).rename_axis("day").reset_index()
    daily["incidents"] = daily["incidents"].fillna(0)
    daily["hotspot_rate"] = daily["hotspot_rate"].ffill().fillna(0)
    daily["avg_risk"] = daily["avg_risk"].ffill().fillna(0)

    daily["rolling_7"] = daily["incidents"].rolling(window=7, min_periods=1).mean()
    daily["rolling_14"] = daily["incidents"].rolling(window=14, min_periods=1).mean()
    daily["trend"] = daily["rolling_7"] - daily["rolling_14"]

    weekly = daily.groupby(daily["day"].dt.dayofweek)["incidents"].mean().to_dict()
    latest_day = daily["day"].max()
    latest_base = float(daily["rolling_7"].iloc[-1])
    latest_trend = float(daily["trend"].iloc[-1])
    latest_hotspot = float(daily["hotspot_rate"].rolling(window=7, min_periods=1).mean().iloc[-1])
    latest_risk = float(daily["avg_risk"].rolling(window=7, min_periods=1).mean().iloc[-1])

    forecast_rows: list[dict[str, Any]] = []
    for offset in range(1, horizon_days + 1):
        future_day = latest_day + pd.Timedelta(days=offset)
        seasonal = float(weekly.get(future_day.dayofweek, latest_base)) - latest_base
        projected_incidents = max(0.0, latest_base + seasonal * 0.35 + latest_trend * 0.55)
        projected_hotspot = min(1.0, max(0.0, latest_hotspot + (latest_trend / max(latest_base, 1.0)) * 0.08))
        projected_risk = min(1.0, max(0.0, latest_risk + (projected_hotspot - 0.5) * 0.06))
        confidence = max(0.52, 0.9 - offset * 0.025)
        forecast_rows.append(
            {
                "date": future_day.strftime("%Y-%m-%d"),
                "predicted_incidents": round(projected_incidents, 2),
                "predicted_hotspot_rate": round(projected_hotspot, 4),
                "predicted_avg_risk": round(projected_risk, 4),
                "confidence": round(confidence, 3),
            }
        )

    history_rows = [
        {
            "date": row.day.strftime("%Y-%m-%d"),
            "incidents": int(row.incidents),
            "hotspot_rate": round(float(row.hotspot_rate), 4),
            "avg_risk": round(float(row.avg_risk), 4),
        }
        for row in daily.tail(30).itertuples()
    ]

    return {
        "history": history_rows,
        "forecast": forecast_rows,
        "filters": {"zone": zone, "crime_type": crime_type, "horizon_days": horizon_days},
        "model_notes": "Forecast uses rolling trend plus weekly seasonality over synthetic incident history.",
    }


def forecast_zone_ranking(df: pd.DataFrame, horizon_days: int = 7) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for zone_name in sorted(df["zone"].dropna().unique().tolist()):
        result = forecast_incident_series(df, horizon_days=horizon_days, zone=zone_name)
        forecast = result["forecast"]
        if not forecast:
            continue

        incidents = sum(item["predicted_incidents"] for item in forecast)
        avg_hotspot = sum(item["predicted_hotspot_rate"] for item in forecast) / len(forecast)
        avg_risk = sum(item["predicted_avg_risk"] for item in forecast) / len(forecast)
        rows.append(
            {
                "zone": zone_name,
                "projected_incidents": round(incidents, 2),
                "projected_hotspot_rate": round(avg_hotspot, 4),
                "projected_avg_risk": round(avg_risk, 4),
            }
        )

    rows.sort(key=lambda item: (item["projected_hotspot_rate"], item["projected_incidents"]), reverse=True)
    return rows[:10]


def forecast_filter_options(df: pd.DataFrame) -> dict[str, list[str]]:
    return {
        "zones": sorted(df["zone"].dropna().astype(str).unique().tolist()),
        "crime_types": sorted(df["crime_type"].dropna().astype(str).unique().tolist()),
    }

```

## backend/app/services/geocode_service.py

`$lang
from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from backend.app.core.config import GEOCODE_CACHE_PATH


class IndiaGeocodeService:
    def __init__(self, cache_path: Path = GEOCODE_CACHE_PATH) -> None:
        self.cache_path = cache_path
        self.cache: dict[str, dict[str, Any]] = {}
        self._load_cache()

    def _load_cache(self) -> None:
        if not self.cache_path.exists():
            self.cache = {}
            return
        try:
            self.cache = json.loads(self.cache_path.read_text(encoding="utf-8"))
        except Exception:
            self.cache = {}

    def _save_cache(self) -> None:
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        self.cache_path.write_text(json.dumps(self.cache, indent=2), encoding="utf-8")

    def geocode_city(self, location_name: str) -> dict[str, Any] | None:
        query = (location_name or "").strip()
        if not query:
            return None

        key = query.lower()
        if key in self.cache:
            return self.cache[key]

        params = urlencode(
            {
                "format": "jsonv2",
                "q": f"{query}, India",
                "countrycodes": "in",
                "limit": 1,
                "addressdetails": 1,
            }
        )
        url = f"https://nominatim.openstreetmap.org/search?{params}"

        req = Request(
            url,
            headers={
                "User-Agent": "ai-crime-hotspot-predictor/1.0 (academic-project)",
                "Accept": "application/json",
            },
        )

        try:
            with urlopen(req, timeout=6) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
        except (HTTPError, URLError, TimeoutError, ValueError):
            return None

        if not payload:
            return None

        top = payload[0]
        result = {
            "name": str(top.get("display_name", query)).split(",")[0],
            "latitude": float(top["lat"]),
            "longitude": float(top["lon"]),
            "source": "nominatim",
        }

        self.cache[key] = result
        self._save_cache()
        return result

```

## backend/app/services/model_service.py

`$lang
from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib
import pandas as pd

from backend.app.core.config import MODEL_PATH


class HotspotModelService:
    def __init__(self, model_path: Path = MODEL_PATH) -> None:
        self.model_path = model_path
        self.artifact: dict[str, Any] | None = None

    def load(self) -> None:
        self.artifact = joblib.load(self.model_path)

    @property
    def model(self):
        if self.artifact is None:
            raise RuntimeError("Model not loaded")
        return self.artifact["model"]

    def predict(self, payload: dict[str, Any]) -> dict[str, Any]:
        df = pd.DataFrame([payload])
        prob = float(self.model.predict_proba(df)[0][1])
        pred = int(prob >= 0.62)
        severity = "Critical" if prob >= 0.80 else "High" if prob >= 0.62 else "Medium" if prob >= 0.45 else "Low"
        return {
            "hotspot_probability": round(prob, 4),
            "hotspot_prediction": pred,
            "severity_band": severity,
        }

```

## frontend/templates/index.html

`$lang
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>AI Crime Hotspot Prediction</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link
      href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;700;800&family=Plus+Jakarta+Sans:wght@500;700&display=swap"
      rel="stylesheet"
    />
    <link
      rel="stylesheet"
      href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"
      integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY="
      crossorigin=""
    />
    <link rel="stylesheet" href="/static/styles.css?v=20260406d" />
  </head>
  <body>
    <main class="layout">
      <header class="topbar">
        <div>
          <p class="tag">MSc AI&DS Final Semester Project</p>
          <h1>AI-Driven Crime Hotspot Intelligence Dashboard</h1>
        </div>
        <div class="badge">Operational View</div>
      </header>

      <section class="toolbar panel">
        <div class="toolbar-left">
          <label>
            Crime Type Filter
            <select id="crimeTypeFilter">
              <option value="">All Types</option>
              <option>Theft</option>
              <option>Burglary</option>
              <option>Assault</option>
              <option>Robbery</option>
              <option>Fraud</option>
              <option>Vandalism</option>
              <option>Cybercrime</option>
            </select>
          </label>
          <label>
            Hotspots on Map
            <select id="topNFilter">
              <option value="50">50</option>
              <option value="80" selected>80</option>
              <option value="120">120</option>
            </select>
          </label>
        </div>
        <button id="refreshBtn" type="button">Refresh Dashboard</button>
      </section>

      <section class="stats" id="statsCards"></section>

      <section class="panel grid-main">
        <article class="subpanel map-panel">
          <div class="panel-head">
            <h2>City Hotspot Map</h2>
          </div>
          <div id="map"></div>
        </article>

        <div class="stack">
          <article class="subpanel">
            <div class="panel-head">
              <h3>Quick Prediction (Type City/Area Name)</h3>
            </div>
            <form id="predictForm">
              <div class="form-grid">
                <label>Location Name (City/Zone)
                  <input name="location_name" id="locationInput" list="locationSuggestions" placeholder="e.g., Bengaluru, Downtown, Market Belt" />
                  <datalist id="locationSuggestions"></datalist>
                </label>
                <label>Crime Type
                  <select name="crime_type">
                    <option>Theft</option>
                    <option>Burglary</option>
                    <option>Assault</option>
                    <option>Robbery</option>
                    <option>Fraud</option>
                    <option>Vandalism</option>
                    <option>Cybercrime</option>
                  </select>
                </label>
                <label>Hour <input type="number" name="hour" min="0" max="23" value="21" required /></label>
                <label>Day (0-6) <input type="number" name="day_of_week" min="0" max="6" value="5" required /></label>
                <label>Month <input type="number" name="month" min="1" max="12" value="10" required /></label>
                <label>Population Density <input type="number" name="population_density" value="12000" required /></label>
                <label>Weather
                  <select name="weather">
                    <option>Clear</option>
                    <option>Cloudy</option>
                    <option>Rainy</option>
                    <option>Stormy</option>
                  </select>
                </label>
                <label>Latitude (Optional)
                  <input id="latitudeInput" step="any" name="latitude" placeholder="Auto from location name" />
                </label>
                <label>Longitude (Optional)
                  <input id="longitudeInput" step="any" name="longitude" placeholder="Auto from location name" />
                </label>
              </div>
              <button type="submit">Run Prediction</button>
            </form>
            <div id="predictResult" class="result"></div>
          </article>

          <article class="subpanel" id="modelMeta"></article>
        </div>
      </section>

      <section class="panel grid-two">
        <article class="subpanel">
          <h3>Hourly Hotspot Pattern</h3>
          <canvas id="hourlyChart"></canvas>
        </article>
        <article class="subpanel">
          <h3>Crime Type Distribution</h3>
          <canvas id="typeChart"></canvas>
        </article>
      </section>

      <section class="panel grid-two">
        <article class="subpanel">
          <h3>Top Risk Zones</h3>
          <div class="table-wrap">
            <table id="zoneTable">
              <thead>
                <tr>
                  <th>Zone</th>
                  <th>Total Incidents</th>
                  <th>Avg Risk</th>
                </tr>
              </thead>
              <tbody></tbody>
            </table>
          </div>
        </article>

        <article class="subpanel">
          <h3>Recent Incidents</h3>
          <div class="table-wrap incidents-wrap">
            <table id="incidentTable">
              <thead>
                <tr>
                  <th>Timestamp</th>
                  <th>Type</th>
                  <th>Zone</th>
                  <th>Risk</th>
                </tr>
              </thead>
              <tbody></tbody>
            </table>
          </div>
        </article>
      </section>

      <section class="panel forecast-panel">
        <div class="panel-head forecast-head">
          <div>
            <h2>Forecasting Dashboard</h2>
            <p class="section-copy">Forward-looking outlook for projected incidents, hotspot intensity, and near-term zone prioritization.</p>
          </div>
        </div>

        <div class="forecast-toolbar">
          <label>
            Forecast Zone
            <select id="forecastZone">
              <option value="">All Zones</option>
            </select>
          </label>
          <label>
            Forecast Crime Type
            <select id="forecastCrimeType">
              <option value="">All Types</option>
            </select>
          </label>
          <label>
            Forecast Horizon
            <select id="forecastHorizon">
              <option value="7">7 Days</option>
              <option value="14" selected>14 Days</option>
              <option value="21">21 Days</option>
              <option value="30">30 Days</option>
            </select>
          </label>
          <button id="forecastRefreshBtn" type="button">Refresh Forecast</button>
        </div>

        <section class="forecast-stats" id="forecastStats"></section>

        <div class="grid-two forecast-grid compact-forecast-grid">
          <article class="subpanel">
            <h3>Forecast Summary</h3>
            <div id="forecastSummary" class="forecast-summary"></div>
          </article>
          <article class="subpanel">
            <h3>Projected Zone Ranking</h3>
            <div class="table-wrap incidents-wrap">
              <table id="forecastZoneTable">
                <thead>
                  <tr>
                    <th>Zone</th>
                    <th>Projected Incidents</th>
                    <th>Hotspot Rate</th>
                    <th>Avg Risk</th>
                  </tr>
                </thead>
                <tbody></tbody>
              </table>
            </div>
          </article>
        </div>
      </section>

      <section class="panel chart-hub-panel">
        <button id="chartToggleBtn" class="chart-toggle-btn" type="button" aria-expanded="false">
          <span>Chart</span>
          <span id="chartToggleIcon">+</span>
        </button>

        <div id="chartHubContent" class="chart-hub-content is-collapsed">
          <div class="grid-three chart-gallery">
            <article class="subpanel chart-card">
              <h3>A. Test Screenshots</h3>
              <div class="screenshot-grid">
                <figure class="screenshot-item">
                  <img src="/static/screenshots/test-dashboard-overview.svg" alt="Operational dashboard test screenshot" />
                  <figcaption>Operational dashboard overview</figcaption>
                </figure>
                <figure class="screenshot-item">
                  <img src="/static/screenshots/test-city-search.svg" alt="City search and pin test screenshot" />
                  <figcaption>City search and geocoding test</figcaption>
                </figure>
                <figure class="screenshot-item">
                  <img src="/static/screenshots/test-forecast-summary.svg" alt="Forecast summary test screenshot" />
                  <figcaption>Forecast summary verification</figcaption>
                </figure>
              </div>
            </article>
          </div>

          <div class="grid-two chart-section-grid">
            <article class="subpanel chart-card">
              <h3>B. Result Analysis Charts</h3>
              <canvas id="resultAnalysisChart"></canvas>
            </article>
            <article class="subpanel chart-card">
              <h3>Result Analysis by Zone</h3>
              <canvas id="zoneAnalysisChart"></canvas>
            </article>
          </div>

          <div class="grid-two chart-section-grid">
            <article class="subpanel chart-card">
              <h3>C. Performance Analysis Charts</h3>
              <canvas id="performanceAnalysisChart"></canvas>
            </article>
            <article class="subpanel chart-card">
              <h3>Model Metric Summary</h3>
              <canvas id="metricSummaryChart"></canvas>
            </article>
          </div>

          <div class="grid-two chart-section-grid">
            <article class="subpanel chart-card">
              <h3>Performance Metrics Breakdown</h3>
              <canvas id="detailedMetricsChart"></canvas>
            </article>
            <article class="subpanel chart-card">
              <h3>Class Support Distribution</h3>
              <canvas id="supportDistributionChart"></canvas>
            </article>
          </div>
        </div>
      </section>
    </main>

    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=" crossorigin=""></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.3/dist/chart.umd.min.js"></script>
    <script src="/static/app.js?v=20260406d"></script>
  </body>
</html>

```

## frontend/static/styles.css

`$lang
:root {
  --bg: #f5f7fb;
  --bg-soft: #edf1f9;
  --panel: #ffffff;
  --panel-2: #f9fbff;
  --text: #0e1a2f;
  --muted: #5d6b84;
  --border: #d9e2f0;
  --brand: #1457ff;
  --brand-soft: #eaf0ff;
  --success: #0b8f5c;
  --danger: #cf2d4f;
  --accent: #ef6a45;
}

* {
  box-sizing: border-box;
}

body {
  margin: 0;
  color: var(--text);
  font-family: "Manrope", sans-serif;
  background:
    radial-gradient(circle at 100% 0%, #e7eeff 0%, rgba(231, 238, 255, 0) 45%),
    linear-gradient(180deg, #f6f8fc 0%, #eef3fa 100%);
}

.layout {
  max-width: 1320px;
  margin: 0 auto;
  padding: 24px;
}

.topbar {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 16px;
  margin-bottom: 16px;
}

h1,
h2,
h3 {
  margin: 0;
  font-family: "Plus Jakarta Sans", sans-serif;
}

h1 {
  margin-top: 6px;
  font-size: clamp(22px, 3vw, 34px);
}

.tag {
  margin: 0;
  font-size: 12px;
  color: var(--muted);
  text-transform: uppercase;
  letter-spacing: 1px;
}

.badge {
  background: var(--brand-soft);
  color: var(--brand);
  border: 1px solid #c7d7ff;
  border-radius: 999px;
  padding: 8px 12px;
  font-size: 12px;
  font-weight: 700;
}

.panel,
.card,
.subpanel {
  border: 1px solid var(--border);
  background: var(--panel);
  border-radius: 14px;
  box-shadow: 0 8px 22px rgba(20, 36, 66, 0.05);
}

.toolbar {
  padding: 12px;
  margin-bottom: 14px;
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  gap: 10px;
}

.toolbar-left {
  display: grid;
  grid-template-columns: repeat(2, minmax(180px, 240px));
  gap: 10px;
}

.stats,
.forecast-stats {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 12px;
  margin-bottom: 14px;
}

.card,
.forecast-card {
  padding: 14px;
}

.card .label,
.forecast-card .label {
  color: var(--muted);
  font-size: 12px;
}

.card .value,
.forecast-card .value {
  margin-top: 5px;
  font-weight: 800;
  font-size: 25px;
}

.forecast-card .subtext {
  margin-top: 4px;
  color: var(--muted);
  font-size: 12px;
}

.grid-main {
  display: grid;
  grid-template-columns: 1.5fr 1fr;
  gap: 14px;
  padding: 14px;
  margin-bottom: 14px;
}

.grid-two {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14px;
  padding: 14px;
  margin-bottom: 14px;
}

.grid-three {
  display: grid;
  grid-template-columns: 1fr;
  gap: 14px;
  padding: 14px;
  margin-bottom: 14px;
}

.subpanel {
  padding: 12px;
  background: var(--panel-2);
}

.panel-head {
  margin-bottom: 8px;
}

.section-copy {
  margin: 6px 0 0;
  color: var(--muted);
  font-size: 13px;
}

.map-panel {
  background: #f4f8ff;
}

#map {
  width: 100%;
  height: 460px;
  border: 1px solid var(--border);
  border-radius: 10px;
}

#resultAnalysisChart,
#zoneAnalysisChart,
#performanceAnalysisChart,
#metricSummaryChart,
#detailedMetricsChart,
#supportDistributionChart {
  width: 100%;
  min-height: 220px;
  max-height: 220px;
}

.chart-section-grid .chart-card {
  padding: 10px;
}

.chart-section-grid .chart-card h3 {
  font-size: 24px;
  margin-bottom: 8px;
}

.stack {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.form-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  margin-bottom: 10px;
}

label {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 12px;
  color: var(--muted);
}

input,
select,
button {
  font: inherit;
  border-radius: 9px;
  border: 1px solid var(--border);
  padding: 8px 10px;
}

input,
select {
  background: #fff;
  color: var(--text);
}

button {
  border: none;
  background: linear-gradient(90deg, #1457ff, #2d7dff);
  color: #fff;
  font-weight: 700;
  cursor: pointer;
}

button:hover {
  filter: brightness(1.05);
}

.result {
  margin-top: 10px;
  font-size: 14px;
  font-weight: 600;
}

.table-wrap {
  overflow-x: auto;
}

.incidents-wrap {
  max-height: 330px;
}

.forecast-panel,
.chart-hub-panel {
  padding: 14px;
  margin-bottom: 14px;
}

.forecast-toolbar {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
  margin-bottom: 14px;
}

.forecast-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}

.forecast-grid,
.chart-section-grid,
.chart-gallery {
  padding: 0;
  margin-bottom: 14px;
}

.compact-forecast-grid {
  grid-template-columns: 1.05fr 1.25fr;
}

.forecast-summary {
  display: grid;
  gap: 10px;
}

.forecast-note {
  border: 1px solid var(--border);
  border-radius: 12px;
  background: linear-gradient(180deg, #ffffff 0%, #f6f9ff 100%);
  padding: 12px;
}

.forecast-note strong {
  display: block;
  margin-bottom: 6px;
}

.chart-toggle-btn {
  width: 100%;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 18px;
  background: linear-gradient(90deg, #eff4ff, #f8fbff);
  color: var(--text);
  border: 1px solid var(--border);
  border-radius: 14px;
  font-size: 24px;
  font-family: "Plus Jakarta Sans", sans-serif;
  margin-bottom: 14px;
}

.chart-hub-content.is-collapsed {
  display: none;
}

.chart-card {
  background: linear-gradient(180deg, #ffffff 0%, #f9fbff 100%);
}

.screenshot-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
}

.screenshot-item {
  margin: 0;
}

.screenshot-item img {
  width: 100%;
  border-radius: 12px;
  border: 1px solid var(--border);
  display: block;
}

.screenshot-item figcaption {
  margin-top: 8px;
  color: var(--muted);
  font-size: 13px;
}

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

th,
td {
  text-align: left;
  padding: 8px;
  border-bottom: 1px solid var(--border);
}

th {
  position: sticky;
  top: 0;
  background: #f6f9ff;
  color: #44516b;
}

@media (max-width: 1100px) {
  .stats,
  .forecast-stats {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .grid-main,
  .grid-two,
  .form-grid,
  .toolbar-left,
  .forecast-toolbar,
  .compact-forecast-grid,
  .screenshot-grid {
    grid-template-columns: 1fr;
  }

  #map {
    height: 320px;
  }
}

```

## frontend/static/app.js

`$lang
const statsCards = document.getElementById("statsCards");
const zoneTable = document.querySelector("#zoneTable tbody");
const incidentTable = document.querySelector("#incidentTable tbody");
const forecastZoneTable = document.querySelector("#forecastZoneTable tbody");
const predictForm = document.getElementById("predictForm");
const predictResult = document.getElementById("predictResult");
const modelMeta = document.getElementById("modelMeta");
const topNFilter = document.getElementById("topNFilter");
const crimeTypeFilter = document.getElementById("crimeTypeFilter");
const refreshBtn = document.getElementById("refreshBtn");
const locationInput = document.getElementById("locationInput");
const locationSuggestions = document.getElementById("locationSuggestions");
const latitudeInput = document.getElementById("latitudeInput");
const longitudeInput = document.getElementById("longitudeInput");
const forecastZoneSelect = document.getElementById("forecastZone");
const forecastCrimeTypeSelect = document.getElementById("forecastCrimeType");
const forecastHorizonSelect = document.getElementById("forecastHorizon");
const forecastRefreshBtn = document.getElementById("forecastRefreshBtn");
const forecastStats = document.getElementById("forecastStats");
const forecastSummary = document.getElementById("forecastSummary");
const chartToggleBtn = document.getElementById("chartToggleBtn");
const chartToggleIcon = document.getElementById("chartToggleIcon");
const chartHubContent = document.getElementById("chartHubContent");

const map = L.map("map").setView([12.9716, 77.5946], 12);
L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 19,
  attribution: "&copy; OpenStreetMap contributors",
}).addTo(map);

const markers = L.layerGroup().addTo(map);
let searchMarker = null;
let resolveTimer = null;
let hourlyChart;
let typeChart;
let resultAnalysisChart;
let zoneAnalysisChart;
let performanceAnalysisChart;
let metricSummaryChart;
let detailedMetricsChart;
let supportDistributionChart;
let latestInsights = null;

function safeNum(value) {
  return Number(value || 0);
}

function average(values) {
  if (!values.length) return 0;
  return values.reduce((sum, value) => sum + safeNum(value), 0) / values.length;
}

function setForecastError(message) {
  forecastStats.innerHTML = "";
  forecastZoneTable.innerHTML = "";
  forecastSummary.innerHTML = `<article class="forecast-note"><strong>Forecast load failed</strong><div>${message}</div></article>`;
}

function renderStats(insights) {
  const cards = [
    ["Total Incidents", insights.total_incidents],
    ["Hotspot Cases", insights.hotspot_incidents],
    ["Hotspot Ratio", `${(safeNum(insights.hotspot_ratio) * 100).toFixed(1)}%`],
    ["Model Accuracy", `${(safeNum(insights.training?.accuracy) * 100).toFixed(1)}%`],
    ["ROC-AUC", `${safeNum(insights.training?.roc_auc).toFixed(3)}`],
  ];

  statsCards.innerHTML = cards
    .map(([label, value]) => `<article class="card"><div class="label">${label}</div><div class="value">${value}</div></article>`)
    .join("");
}

function renderModelMeta(training) {
  modelMeta.innerHTML = `
    <h3>Model Snapshot</h3>
    <p><strong>Train Rows:</strong> ${training?.rows_train ?? "-"}</p>
    <p><strong>Test Rows:</strong> ${training?.rows_test ?? "-"}</p>
    <p><strong>Positive Rate:</strong> ${((training?.positive_rate ?? 0) * 100).toFixed(1)}%</p>
  `;
}

function renderZoneTable(zones) {
  zoneTable.innerHTML = zones
    .slice(0, 10)
    .map((z) => `<tr><td>${z.zone}</td><td>${z.total}</td><td>${safeNum(z.avg_risk).toFixed(3)}</td></tr>`)
    .join("");
}

function renderIncidentTable(incidents) {
  incidentTable.innerHTML = incidents
    .slice(0, 25)
    .map((r) => `<tr><td>${new Date(r.timestamp).toLocaleString()}</td><td>${r.crime_type}</td><td>${r.zone}</td><td>${safeNum(r.risk_score).toFixed(3)}</td></tr>`)
    .join("");
}

function renderCharts(insights) {
  const hours = insights.hourly_pattern || [];
  const types = insights.top_crime_types || [];

  if (hourlyChart) hourlyChart.destroy();
  if (typeChart) typeChart.destroy();

  hourlyChart = new Chart(document.getElementById("hourlyChart"), {
    type: "line",
    data: {
      labels: hours.map((h) => h.hour),
      datasets: [{
        label: "Hotspot Rate",
        data: hours.map((h) => Number(h.hotspot_rate || 0)),
        borderColor: "#1457ff",
        backgroundColor: "rgba(20, 87, 255, 0.16)",
        tension: 0.35,
        fill: true,
      }],
    },
    options: { scales: { y: { min: 0, max: 1 } } },
  });

  typeChart = new Chart(document.getElementById("typeChart"), {
    type: "bar",
    data: {
      labels: types.map((t) => t.crime_type),
      datasets: [{
        label: "Incidents",
        data: types.map((t) => t.total),
        backgroundColor: ["#1457ff", "#2d7dff", "#5b9cff", "#58b7ff", "#44b09e", "#39a86d", "#7f8ea7"],
      }],
    },
  });
}

function renderHotspots(hotspots) {
  markers.clearLayers();
  hotspots.forEach((h) => {
    const intensity = Math.min(1, Number(h.hotspot_rate || 0));
    const radius = 5 + intensity * 14;
    const color = intensity > 0.7 ? "#cf2d4f" : intensity > 0.5 ? "#1457ff" : "#0b8f5c";

    L.circleMarker([h.latitude, h.longitude], {
      radius,
      color,
      fillColor: color,
      fillOpacity: 0.3,
      weight: 1,
    })
      .bindPopup(`Incidents: ${h.incidents}<br>Avg Risk: ${Number(h.avg_risk).toFixed(3)}<br>Hotspot Rate: ${(Number(h.hotspot_rate) * 100).toFixed(1)}%`)
      .addTo(markers);
  });
}

function renderForecastStats(summary, series) {
  const peakDay = summary.peak_forecast_day;
  const cards = [
    { label: "Projected Incidents", value: safeNum(summary.total_projected_incidents).toFixed(1), subtext: `Next ${series.filters.horizon_days} days` },
    { label: "Average Confidence", value: `${(safeNum(summary.average_confidence) * 100).toFixed(1)}%`, subtext: "Forecast envelope" },
    { label: "Peak Hotspot Rate", value: peakDay ? `${(safeNum(peakDay.predicted_hotspot_rate) * 100).toFixed(1)}%` : "0.0%", subtext: peakDay ? peakDay.date : "No forecast" },
    { label: "Average Forecast Risk", value: `${(average(series.forecast.map((item) => item.predicted_avg_risk)) * 100).toFixed(1)}%`, subtext: "Expected risk level" },
  ];

  forecastStats.innerHTML = cards
    .map((card) => `<article class="card forecast-card"><div class="label">${card.label}</div><div class="value">${card.value}</div><div class="subtext">${card.subtext}</div></article>`)
    .join("");
}

function renderForecastSummary(summary, series) {
  const peakDay = summary.peak_forecast_day;
  forecastSummary.innerHTML = `
    <article class="forecast-note">
      <strong>Model Assumption</strong>
      <div>${series.model_notes}</div>
    </article>
    <article class="forecast-note">
      <strong>Peak Forecast Window</strong>
      <div>${peakDay ? `${peakDay.date} with ${peakDay.predicted_incidents} projected incidents and ${(peakDay.predicted_hotspot_rate * 100).toFixed(1)}% hotspot rate.` : "No forecast available."}</div>
    </article>
    <article class="forecast-note">
      <strong>Current Scope</strong>
      <div>Zone: ${series.filters.zone || "All Zones"} | Crime Type: ${series.filters.crime_type || "All Types"} | Horizon: ${series.filters.horizon_days} days</div>
    </article>
  `;
}

function renderForecastZoneTable(rows) {
  forecastZoneTable.innerHTML = rows
    .map((row) => `<tr><td>${row.zone}</td><td>${safeNum(row.projected_incidents).toFixed(1)}</td><td>${(safeNum(row.projected_hotspot_rate) * 100).toFixed(1)}%</td><td>${(safeNum(row.projected_avg_risk) * 100).toFixed(1)}%</td></tr>`)
    .join("");
}

function renderChartHub(insights) {
  const topTypes = (insights.top_crime_types || []).slice(0, 5);
  const topZones = (insights.zone_risk || []).slice(0, 5);
  const report = insights.training?.classification_report || {};
  const positive = report["1"] || {};
  const negative = report["0"] || {};
  const weighted = report["weighted avg"] || {};

  if (resultAnalysisChart) resultAnalysisChart.destroy();
  if (zoneAnalysisChart) zoneAnalysisChart.destroy();
  if (performanceAnalysisChart) performanceAnalysisChart.destroy();
  if (metricSummaryChart) metricSummaryChart.destroy();
  if (detailedMetricsChart) detailedMetricsChart.destroy();
  if (supportDistributionChart) supportDistributionChart.destroy();

  resultAnalysisChart = new Chart(document.getElementById("resultAnalysisChart"), {
    type: "bar",
    data: {
      labels: topTypes.map((item) => item.crime_type),
      datasets: [{
        label: "Incident Count",
        data: topTypes.map((item) => item.total),
        backgroundColor: ["#1457ff", "#2d7dff", "#5b9cff", "#58b7ff", "#7b95ff"],
      }],
    },
    options: { responsive: true, maintainAspectRatio: false },
  });

  zoneAnalysisChart = new Chart(document.getElementById("zoneAnalysisChart"), {
    type: "line",
    data: {
      labels: topZones.map((item) => item.zone),
      datasets: [{
        label: "Average Risk",
        data: topZones.map((item) => item.avg_risk),
        borderColor: "#ef6a45",
        backgroundColor: "rgba(239, 106, 69, 0.18)",
        tension: 0.32,
        fill: true,
      }],
    },
    options: { responsive: true, maintainAspectRatio: false },
  });

  performanceAnalysisChart = new Chart(document.getElementById("performanceAnalysisChart"), {
    type: "radar",
    data: {
      labels: ["Precision", "Recall", "F1-Score"],
      datasets: [
        {
          label: "Hotspot Class",
          data: [positive.precision || 0, positive.recall || 0, positive["f1-score"] || 0],
          borderColor: "#1457ff",
          backgroundColor: "rgba(20, 87, 255, 0.14)",
        },
        {
          label: "Non-Hotspot Class",
          data: [negative.precision || 0, negative.recall || 0, negative["f1-score"] || 0],
          borderColor: "#ef6a45",
          backgroundColor: "rgba(239, 106, 69, 0.14)",
        },
      ],
    },
    options: { responsive: true, maintainAspectRatio: false, scales: { r: { min: 0, max: 1 } } },
  });

  metricSummaryChart = new Chart(document.getElementById("metricSummaryChart"), {
    type: "doughnut",
    data: {
      labels: ["Accuracy", "ROC-AUC", "Weighted F1"],
      datasets: [{
        data: [insights.training?.accuracy || 0, insights.training?.roc_auc || 0, weighted["f1-score"] || 0],
        backgroundColor: ["#1457ff", "#44b09e", "#ef6a45"],
      }],
    },
    options: { responsive: true, maintainAspectRatio: false },
  });

  detailedMetricsChart = new Chart(document.getElementById("detailedMetricsChart"), {
    type: "bar",
    data: {
      labels: ["Precision", "Recall", "F1-Score"],
      datasets: [
        { label: "Hotspot Class", data: [positive.precision || 0, positive.recall || 0, positive["f1-score"] || 0], backgroundColor: "#1457ff" },
        { label: "Non-Hotspot Class", data: [negative.precision || 0, negative.recall || 0, negative["f1-score"] || 0], backgroundColor: "#ef6a45" },
        { label: "Weighted Avg", data: [weighted.precision || 0, weighted.recall || 0, weighted["f1-score"] || 0], backgroundColor: "#44b09e" },
      ],
    },
    options: { responsive: true, maintainAspectRatio: false, scales: { y: { min: 0, max: 1 } } },
  });

  supportDistributionChart = new Chart(document.getElementById("supportDistributionChart"), {
    type: "pie",
    data: {
      labels: ["Non-Hotspot Support", "Hotspot Support"],
      datasets: [{
        data: [negative.support || 0, positive.support || 0],
        backgroundColor: ["#ef6a45", "#1457ff"],
      }],
    },
    options: { responsive: true, maintainAspectRatio: false },
  });
}

async function resolveAndPinLocation() {
  const q = (locationInput.value || "").trim();
  if (q.length < 2) return;

  const res = await fetch(`/api/resolve-location?location_name=${encodeURIComponent(q)}`);
  if (!res.ok) return;

  const data = await res.json();
  const lat = Number(data.latitude);
  const lon = Number(data.longitude);

  latitudeInput.value = lat.toFixed(6);
  longitudeInput.value = lon.toFixed(6);

  if (searchMarker) {
    map.removeLayer(searchMarker);
  }

  searchMarker = L.marker([lat, lon]).addTo(map).bindPopup(`Selected: ${data.name}`).openPopup();
  map.setView([lat, lon], 10);
}

async function loadLocationSuggestions(q = "") {
  const res = await fetch(`/api/locations?q=${encodeURIComponent(q)}&limit=10`);
  if (!res.ok) return;
  const names = await res.json();
  locationSuggestions.innerHTML = names.map((n) => `<option value="${n}"></option>`).join("");
}

async function loadForecastOptions() {
  const res = await fetch("/api/forecast/options");
  if (!res.ok) {
    throw new Error(`Forecast options request failed with status ${res.status}`);
  }
  const data = await res.json();
  forecastZoneSelect.innerHTML = `<option value="">All Zones</option>${data.zones.map((item) => `<option value="${item}">${item}</option>`).join("")}`;
  forecastCrimeTypeSelect.innerHTML = `<option value="">All Types</option>${data.crime_types.map((item) => `<option value="${item}">${item}</option>`).join("")}`;
}

async function loadForecastDashboard() {
  const params = new URLSearchParams();
  params.set("horizon_days", forecastHorizonSelect.value);
  if (forecastZoneSelect.value) params.set("zone", forecastZoneSelect.value);
  if (forecastCrimeTypeSelect.value) params.set("crime_type", forecastCrimeTypeSelect.value);

  const res = await fetch(`/api/forecast/overview?${params.toString()}`);
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`Forecast overview request failed with status ${res.status}: ${text}`);
  }

  const payload = await res.json();
  renderForecastStats(payload.summary, payload.series);
  renderForecastSummary(payload.summary, payload.series);
  renderForecastZoneTable(payload.zone_ranking || []);
}

async function loadDashboard() {
  const topN = Number(topNFilter.value || 80);
  const typeFilter = crimeTypeFilter.value;

  const [insightsRes, hotspotsRes, crimesRes] = await Promise.all([
    fetch("/api/insights"),
    fetch(`/api/hotspots?top_n=${topN}`),
    fetch(typeFilter ? `/api/crimes?crime_type=${encodeURIComponent(typeFilter)}&limit=300` : "/api/crimes?limit=300"),
  ]);

  const insights = await insightsRes.json();
  const hotspots = await hotspotsRes.json();
  const crimes = crimesRes.ok ? await crimesRes.json() : [];

  latestInsights = insights;
  renderStats(insights);
  renderModelMeta(insights.training || {});
  renderZoneTable(insights.zone_risk || []);
  renderIncidentTable(crimes || []);
  renderCharts(insights);
  renderHotspots(hotspots || []);
  renderChartHub(insights);
}

async function initializeDashboard() {
  try {
    await loadDashboard();
  } catch (err) {
    console.error(err);
    predictResult.textContent = "Failed to load dashboard data.";
    predictResult.style.color = "#cf2d4f";
  }

  try {
    await loadLocationSuggestions();
  } catch (err) {
    console.error(err);
  }

  try {
    await loadForecastOptions();
    await loadForecastDashboard();
  } catch (err) {
    console.error(err);
    setForecastError(err.message || "Check backend status and retry.");
  }
}

predictForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const formData = new FormData(predictForm);
  const payload = Object.fromEntries(formData.entries());

  const latRaw = String(payload.latitude || "").trim();
  const lonRaw = String(payload.longitude || "").trim();
  const locRaw = String(payload.location_name || "").trim();

  if (latRaw) payload.latitude = Number(latRaw);
  else delete payload.latitude;

  if (lonRaw) payload.longitude = Number(lonRaw);
  else delete payload.longitude;

  if (!locRaw) delete payload.location_name;

  ["hour", "day_of_week", "month", "population_density"].forEach((k) => (payload[k] = Number(payload[k])));

  const res = await fetch("/api/predict", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Prediction failed." }));
    predictResult.textContent = err.detail || "Prediction failed. Check input values.";
    predictResult.style.color = "#cf2d4f";
    return;
  }

  const data = await res.json();
  const prob = (Number(data.hotspot_probability) * 100).toFixed(2);
  const where = data.resolved_location ? ` | Location: ${data.resolved_location}` : "";
  predictResult.style.color = data.hotspot_prediction === 1 ? "#1457ff" : "#0b8f5c";
  predictResult.innerHTML = `Hotspot Probability: <strong>${prob}%</strong> | Prediction: <strong>${data.hotspot_prediction}</strong> | Severity: <strong>${data.severity_band}</strong>${where}`;

  if (Number.isFinite(data.resolved_latitude) && Number.isFinite(data.resolved_longitude)) {
    if (searchMarker) map.removeLayer(searchMarker);
    searchMarker = L.marker([data.resolved_latitude, data.resolved_longitude])
      .addTo(map)
      .bindPopup(`Predicted: ${data.resolved_location || "Selected location"}`)
      .openPopup();
    map.setView([data.resolved_latitude, data.resolved_longitude], 10);
  }
});

locationInput.addEventListener("input", async () => {
  await loadLocationSuggestions(locationInput.value);

  if (resolveTimer) clearTimeout(resolveTimer);
  resolveTimer = setTimeout(() => {
    resolveAndPinLocation().catch(() => {});
  }, 500);
});

locationInput.addEventListener("change", () => {
  resolveAndPinLocation().catch(() => {});
});

locationInput.addEventListener("blur", () => {
  resolveAndPinLocation().catch(() => {});
});

refreshBtn.addEventListener("click", () => {
  loadDashboard().catch((err) => {
    console.error(err);
    predictResult.textContent = "Failed to refresh dashboard data.";
    predictResult.style.color = "#cf2d4f";
  });
});

forecastRefreshBtn.addEventListener("click", () => {
  loadForecastDashboard().catch((err) => {
    console.error(err);
    setForecastError(err.message || "Check backend status and retry.");
  });
});

chartToggleBtn.addEventListener("click", () => {
  const isCollapsed = chartHubContent.classList.toggle("is-collapsed");
  chartToggleBtn.setAttribute("aria-expanded", String(!isCollapsed));
  chartToggleIcon.textContent = isCollapsed ? "+" : "-";
  if (!isCollapsed && latestInsights) {
    renderChartHub(latestInsights);
  }
});

topNFilter.addEventListener("change", () => refreshBtn.click());
crimeTypeFilter.addEventListener("change", () => refreshBtn.click());
forecastZoneSelect.addEventListener("change", () => forecastRefreshBtn.click());
forecastCrimeTypeSelect.addEventListener("change", () => forecastRefreshBtn.click());
forecastHorizonSelect.addEventListener("change", () => forecastRefreshBtn.click());

initializeDashboard();

```

## scripts/generate_synthetic_data.py

`$lang
from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd


@dataclass
class HotspotCenter:
    name: str
    lat: float
    lon: float
    spread: float
    weight: float


def generate_dataset(rows: int, seed: int, city: str) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    centers = [
        HotspotCenter("Downtown", 12.9716, 77.5946, 0.025, 1.0),
        HotspotCenter("Transit Hub", 12.9762, 77.6033, 0.015, 0.9),
        HotspotCenter("Market Belt", 12.9620, 77.5810, 0.020, 0.8),
        HotspotCenter("Industrial Edge", 12.9885, 77.6400, 0.030, 0.7),
    ]

    center_probs = np.array([c.weight for c in centers], dtype=float)
    center_probs /= center_probs.sum()

    chosen = rng.choice(len(centers), size=rows, p=center_probs)

    lats = np.empty(rows)
    lons = np.empty(rows)
    zones = []

    for i, idx in enumerate(chosen):
        c = centers[idx]
        lats[i] = rng.normal(c.lat, c.spread)
        lons[i] = rng.normal(c.lon, c.spread)
        zones.append(c.name)

    timestamps = pd.to_datetime("2022-01-01") + pd.to_timedelta(
        rng.integers(0, 365 * 24 * 60, size=rows), unit="m"
    )

    crime_types = np.array(
        ["Theft", "Burglary", "Assault", "Robbery", "Fraud", "Vandalism", "Cybercrime"]
    )
    crime_weights = np.array([0.24, 0.14, 0.18, 0.12, 0.10, 0.15, 0.07], dtype=float)
    crime_weights /= crime_weights.sum()
    ctype = rng.choice(crime_types, size=rows, p=crime_weights)

    weather = rng.choice(["Clear", "Cloudy", "Rainy", "Stormy"], size=rows, p=[0.42, 0.24, 0.27, 0.07])
    pop_density = rng.integers(2000, 32000, size=rows)

    hour = pd.Series(timestamps).dt.hour.to_numpy()
    dow = pd.Series(timestamps).dt.dayofweek.to_numpy()

    night_factor = np.where((hour >= 20) | (hour <= 4), 1.0, 0.35)
    weekend_factor = np.where(dow >= 5, 0.4, 0.0)
    weather_factor = np.select(
        [weather == "Stormy", weather == "Rainy", weather == "Cloudy"],
        [0.7, 0.45, 0.2],
        default=0.0,
    )
    type_factor_map = {
        "Robbery": 0.9,
        "Assault": 0.85,
        "Burglary": 0.7,
        "Theft": 0.55,
        "Vandalism": 0.45,
        "Fraud": 0.3,
        "Cybercrime": 0.25,
    }
    type_factor = np.array([type_factor_map[t] for t in ctype])

    geo_factor = np.zeros(rows)
    for c in centers:
        dist2 = ((lats - c.lat) ** 2 + (lons - c.lon) ** 2) / (c.spread**2)
        geo_factor += c.weight * np.exp(-0.5 * dist2)

    density_scaled = (pop_density - pop_density.min()) / (pop_density.max() - pop_density.min())

    risk = 0.22 + 0.42 * np.tanh(geo_factor / 2.0) + 0.20 * night_factor + 0.10 * weekend_factor
    risk += 0.18 * weather_factor + 0.20 * type_factor + 0.12 * density_scaled
    risk += rng.normal(0.0, 0.07, size=rows)
    risk = np.clip(risk, 0.02, 0.99)

    label = (risk >= 0.62).astype(int)

    severity = np.select(
        [risk >= 0.80, risk >= 0.62, risk >= 0.45],
        ["Critical", "High", "Medium"],
        default="Low",
    )

    return pd.DataFrame(
        {
            "city": city,
            "timestamp": timestamps,
            "latitude": lats.round(6),
            "longitude": lons.round(6),
            "zone": zones,
            "crime_type": ctype,
            "severity": severity,
            "weather": weather,
            "population_density": pop_density,
            "risk_score": risk.round(4),
            "hotspot_label": label,
        }
    ).sort_values("timestamp")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic crime dataset")
    parser.add_argument("--rows", type=int, default=50000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--city", type=str, default="Bengaluru")
    parser.add_argument("--output", type=Path, default=Path("data/raw/crime_incidents_synthetic.csv"))
    args = parser.parse_args()

    args.output.parent.mkdir(parents=True, exist_ok=True)
    df = generate_dataset(args.rows, args.seed, args.city)
    df.to_csv(args.output, index=False)

    print(f"Saved synthetic dataset: {args.output} ({len(df)} rows)")
    print(df.head(3).to_string(index=False))


if __name__ == "__main__":
    main()

```

## scripts/train_model.py

`$lang
from __future__ import annotations

import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


FEATURES = [
    "latitude",
    "longitude",
    "hour",
    "day_of_week",
    "month",
    "crime_type",
    "weather",
    "population_density",
]
TARGET = "hotspot_label"


def add_time_features(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["timestamp"] = pd.to_datetime(out["timestamp"])
    out["hour"] = out["timestamp"].dt.hour
    out["day_of_week"] = out["timestamp"].dt.dayofweek
    out["month"] = out["timestamp"].dt.month
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Train crime hotspot model")
    parser.add_argument("--input", type=Path, default=Path("data/raw/crime_incidents_synthetic.csv"))
    parser.add_argument("--model-out", type=Path, default=Path("artifacts/models/hotspot_model.joblib"))
    parser.add_argument("--report-out", type=Path, default=Path("artifacts/reports/model_report.json"))
    parser.add_argument("--processed-out", type=Path, default=Path("data/processed/crime_incidents_processed.csv"))
    args = parser.parse_args()

    df = pd.read_csv(args.input)
    df = add_time_features(df)

    X = df[FEATURES]
    y = df[TARGET]

    numeric_features = ["latitude", "longitude", "hour", "day_of_week", "month", "population_density"]
    categorical_features = ["crime_type", "weather"]

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), numeric_features),
            ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features),
        ]
    )

    model = RandomForestClassifier(
        n_estimators=240,
        max_depth=18,
        min_samples_split=6,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1,
        class_weight="balanced_subsample",
    )

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("classifier", model),
        ]
    )

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    pipeline.fit(X_train, y_train)
    y_pred = pipeline.predict(X_test)
    y_prob = pipeline.predict_proba(X_test)[:, 1]

    accuracy = float(accuracy_score(y_test, y_pred))
    roc_auc = float(roc_auc_score(y_test, y_prob))
    report = classification_report(y_test, y_pred, output_dict=True)

    args.model_out.parent.mkdir(parents=True, exist_ok=True)
    args.report_out.parent.mkdir(parents=True, exist_ok=True)
    args.processed_out.parent.mkdir(parents=True, exist_ok=True)

    training_artifact = {
        "model": pipeline,
        "features": FEATURES,
        "threshold": 0.62,
        "city": str(df["city"].iloc[0]) if "city" in df.columns and not df.empty else "Unknown",
    }
    joblib.dump(training_artifact, args.model_out)

    payload = {
        "rows_total": int(len(df)),
        "rows_train": int(len(X_train)),
        "rows_test": int(len(X_test)),
        "accuracy": round(accuracy, 4),
        "roc_auc": round(roc_auc, 4),
        "positive_rate": round(float(np.mean(y)), 4),
        "classification_report": report,
    }

    with args.report_out.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    df.to_csv(args.processed_out, index=False)

    print(f"Saved model: {args.model_out}")
    print(f"Saved report: {args.report_out}")
    print(f"Accuracy={accuracy:.4f} ROC-AUC={roc_auc:.4f}")


if __name__ == "__main__":
    main()

```

