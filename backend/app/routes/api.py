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
