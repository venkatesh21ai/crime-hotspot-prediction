from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Query, Request

from backend.app.services.data_service import (
    area_suggestions,
    featured_record,
    filter_records,
    map_points,
    resolve_location,
)

router = APIRouter(prefix="/api", tags=["tamil-nadu-crime-search"])


def get_records(request: Request):
    return request.app.state.records


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/areas")
def areas(
    q: str = Query(default=""),
    limit: int = Query(default=10, ge=1, le=50),
    records=Depends(get_records),
) -> list[str]:
    return area_suggestions(records, q=q, limit=limit)


@router.get("/map-points")
def map_points_endpoint(records=Depends(get_records)) -> list[dict[str, Any]]:
    return map_points(records)


@router.get("/resolve-location")
def resolve_location_endpoint(
    q: str = Query(..., min_length=2),
    records=Depends(get_records),
) -> dict[str, Any]:
    resolved = resolve_location(records, q=q)
    return resolved or {}


@router.get("/records")
def records_endpoint(
    q: str = Query(default=""),
    limit: int = Query(default=20, ge=1, le=50),
    records=Depends(get_records),
) -> list[dict[str, Any]]:
    return filter_records(records, q=q, limit=limit)


@router.get("/featured")
def featured(
    q: str = Query(default=""),
    records=Depends(get_records),
) -> dict[str, Any]:
    if not (q or "").strip():
        return {"record": None}
    return {"record": featured_record(records, q=q)}
