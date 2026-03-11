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
