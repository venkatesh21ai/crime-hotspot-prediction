from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, File, HTTPException, Query, Request, UploadFile

from backend.app_20credit.services.research_data_service import (
    district_map_points,
    district_month_detail,
    district_month_series,
    exact_month_records,
    latest_month_snapshot,
    list_districts,
    load_exact_month_source,
    overview_metrics,
    resolve_district,
    save_official_upload,
    source_metadata,
)
from backend.app_20credit.services.research_model_service import ResearchModelService

router = APIRouter(prefix="/api/research", tags=["20-credit-extension"])
model_service = ResearchModelService()


def get_frame(request: Request):
    return request.app.state.monthly_frame


def get_exact_month_frame(request: Request):
    return request.app.state.exact_month_frame


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/overview")
def overview(frame=Depends(get_frame)) -> dict[str, Any]:
    return overview_metrics(frame)


@router.get("/source-metadata")
def metadata() -> dict[str, Any]:
    return source_metadata()


@router.get("/districts")
def districts(frame=Depends(get_frame)) -> list[dict[str, Any]]:
    return list_districts(frame)


@router.get("/resolve")
def resolve(q: str = Query(..., min_length=2), frame=Depends(get_frame)) -> dict[str, Any]:
    match = resolve_district(q)
    if not match:
        return {}
    snapshot = latest_month_snapshot(frame, match.district)
    return {
        "district": match.district,
        "lat": match.lat,
        "lon": match.lon,
        "snapshot": snapshot,
    }


@router.get("/map-points")
def map_points(frame=Depends(get_frame)) -> list[dict[str, Any]]:
    return district_map_points(frame)


@router.get("/series")
def series(district: str = Query(...), frame=Depends(get_frame)) -> list[dict[str, Any]]:
    return district_month_series(frame, district)


@router.get("/month-detail")
def month_detail(
    district: str = Query(...),
    year: int = Query(..., ge=2000, le=2026),
    month: int = Query(..., ge=1, le=12),
    frame=Depends(get_frame),
) -> dict[str, Any]:
    return district_month_detail(frame, district=district, year=year, month=month)


@router.get("/exact-month")
def exact_month(
    year: int = Query(..., ge=2000, le=2026),
    month: int = Query(..., ge=1, le=12),
    district: str | None = Query(default=None),
    frame=Depends(get_exact_month_frame),
) -> list[dict[str, Any]]:
    return exact_month_records(frame, year=year, month=month, district=district)


@router.get("/models")
def models() -> dict[str, Any]:
    return model_service.metrics


@router.get("/live-monitor")
def live_monitor(district: str = Query(...), frame=Depends(get_frame)) -> dict[str, Any]:
    snapshot = latest_month_snapshot(frame, district)
    outlook = model_service.district_outlook(frame, district)
    forecast = model_service.forecast_horizon(frame, district, horizon=3)
    return {
        "snapshot": snapshot,
        "outlook": outlook,
        "forecast": forecast,
    }


@router.post("/upload-official-csv")
async def upload_official_csv(request: Request, file: UploadFile = File(...)) -> dict[str, Any]:
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV uploads are supported in this module.")
    content = await file.read()
    metadata = save_official_upload(file.filename, content)
    request.app.state.exact_month_frame = load_exact_month_source()
    return metadata
