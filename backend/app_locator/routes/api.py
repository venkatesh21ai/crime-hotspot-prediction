from __future__ import annotations

import json
from typing import Any

from fastapi import APIRouter, Depends, Query, Request

from backend.app_locator.services.location_service import (
    area_suggestions,
    district_overview,
    load_location_records,
    map_points,
    resolve_query,
    search_incidents,
)

router = APIRouter(prefix="/api/locator", tags=["exact-location-lab"])


def get_records(request: Request):
    return request.app.state.location_records


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/areas")
def areas(
    q: str = Query(default=""),
    limit: int = Query(default=12, ge=1, le=50),
    records=Depends(get_records),
) -> list[str]:
    return area_suggestions(records, q=q, limit=limit)


@router.get("/resolve")
def resolve(q: str = Query(..., min_length=2), records=Depends(get_records)) -> dict[str, Any]:
    return resolve_query(records, q=q)


@router.get("/incidents")
def incidents(
    q: str = Query(..., min_length=2),
    limit: int = Query(default=25, ge=1, le=100),
    records=Depends(get_records),
) -> list[dict[str, Any]]:
    return search_incidents(records, q=q, limit=limit)


@router.get("/map-points")
def points(records=Depends(get_records)) -> list[dict[str, Any]]:
    return map_points(records)


@router.get("/district-overview")
def overview(q: str = Query(..., min_length=2), records=Depends(get_records)) -> dict[str, Any]:
    return district_overview(records, q=q)
