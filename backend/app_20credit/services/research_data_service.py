from __future__ import annotations

import json
import math
from io import BytesIO
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from backend.app_20credit.config import (
    CRIME_COLUMNS,
    DISTRICTS,
    MONTHLY_DATA_PATH,
    OFFICIAL_UPLOAD_METADATA_PATH,
    OFFICIAL_UPLOAD_PATH,
    UPLOAD_TEMPLATE_PATH,
)


@dataclass(frozen=True)
class DistrictMatch:
    district: str
    lat: float
    lon: float


REQUIRED_UPLOAD_COLUMNS = [
    "district",
    "year",
    "month",
    "incident_count",
    "murder_cases",
    "attempt_to_murder_cases",
    "women_safety_cases",
    "sexual_offence_cases",
    "cyber_crime_cases",
    "property_crime_cases",
    "economic_offence_cases",
    "arrests_made",
    "charge_sheet_rate",
]


def _district_frame() -> pd.DataFrame:
    return pd.DataFrame(DISTRICTS)


def _district_seed(name: str) -> int:
    return sum(ord(ch) for ch in name)


def _bootstrap_monthly_dataset() -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    months = pd.period_range("2000-01", "2026-04", freq="M")
    crime_weights = np.array([0.08, 0.11, 0.24, 0.14, 0.10, 0.21, 0.12])

    for district_info in DISTRICTS:
        district = district_info["district"]
        lat = district_info["lat"]
        lon = district_info["lon"]
        seed = _district_seed(district)
        rng = np.random.default_rng(seed)
        base_load = 130 + (seed % 70)
        urban_factor = 1.0 + ((seed % 9) / 20)
        coastal_factor = 1.1 if district in {"Chennai", "Nagapattinam", "Thoothukudi", "Kanyakumari", "Cuddalore"} else 1.0

        previous_total = None
        for index, period in enumerate(months):
            year = period.year
            month = period.month
            seasonal_wave = 1.0 + 0.12 * math.sin((month - 1) / 12 * 2 * math.pi)
            festival_pressure = 62 + ((month in {1, 4, 8, 10, 11}) * 14) + rng.integers(-5, 6)
            monsoon_pressure = 40 + ((month in {10, 11, 12}) * 18) + rng.integers(-6, 7)
            tourism_pressure = 48 + ((district in {"Chennai", "Madurai", "Coimbatore", "Kanyakumari", "Nilgiris"}) * 16) + rng.integers(-7, 8)
            cyber_pressure = 35 + ((district in {"Chennai", "Coimbatore", "Madurai", "Tiruchirappalli"}) * 18) + rng.integers(-5, 6)
            women_safety_pressure = 44 + rng.integers(-6, 7)
            policing_index = 58 + ((district in {"Chennai", "Coimbatore", "Madurai"}) * 14) + rng.integers(-4, 5)
            charge_sheet_rate = round(0.62 + (policing_index / 300) + rng.normal(0, 0.03), 3)
            arrests_made = max(12, int((base_load * seasonal_wave * urban_factor * coastal_factor) * (0.46 + rng.random() * 0.16)))

            total_incidents = int(
                (base_load * seasonal_wave * urban_factor * coastal_factor)
                + 0.3 * festival_pressure
                + 0.25 * monsoon_pressure
                + 0.22 * tourism_pressure
                + 0.18 * cyber_pressure
                + rng.normal(0, 8)
            )
            total_incidents = max(total_incidents, 95)
            if year == 2026:
                total_incidents += 6

            crime_split = rng.dirichlet(crime_weights * 20)
            counts = np.maximum(1, np.round(crime_split * total_incidents).astype(int))
            difference = total_incidents - int(counts.sum())
            counts[0] += difference
            counts = np.maximum(counts, 1)

            if previous_total is None:
                trend_delta = 0
            else:
                trend_delta = total_incidents - previous_total
            previous_total = total_incidents

            rows.append(
                {
                    "district": district,
                    "year": year,
                    "month": month,
                    "month_label": period.strftime("%b %Y"),
                    "month_start": f"{year}-{month:02d}-01",
                    "latitude": lat,
                    "longitude": lon,
                    "incident_count": int(total_incidents),
                    "arrests_made": arrests_made,
                    "charge_sheet_rate": max(0.45, min(charge_sheet_rate, 0.96)),
                    "festival_pressure_index": festival_pressure,
                    "monsoon_pressure_index": monsoon_pressure,
                    "tourism_pressure_index": tourism_pressure,
                    "cyber_pressure_index": cyber_pressure,
                    "women_safety_pressure_index": women_safety_pressure,
                    "policing_index": policing_index,
                    "trend_delta": trend_delta,
                    "murder_cases": int(counts[0]),
                    "attempt_to_murder_cases": int(counts[1]),
                    "women_safety_cases": int(counts[2]),
                    "sexual_offence_cases": int(counts[3]),
                    "cyber_crime_cases": int(counts[4]),
                    "property_crime_cases": int(counts[5]),
                    "economic_offence_cases": int(counts[6]),
                    "real_time_status": "live" if (year == 2026 and month == 4) else "historical",
                }
            )

    frame = pd.DataFrame(rows)
    frame = frame.sort_values(["district", "year", "month"]).reset_index(drop=True)
    district_thresholds = frame.groupby("district")["incident_count"].transform(lambda s: s.quantile(0.72))
    frame["high_risk_month"] = (frame["incident_count"] >= district_thresholds).astype(int)
    frame["next_month_incident_count"] = (
        frame.groupby("district")["incident_count"].shift(-1).fillna(frame["incident_count"] + 4).round().astype(int)
    )
    frame["month_key"] = frame["year"] * 100 + frame["month"]
    return frame


def ensure_monthly_dataset() -> pd.DataFrame:
    MONTHLY_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    if MONTHLY_DATA_PATH.exists():
        existing = pd.read_csv(MONTHLY_DATA_PATH)
        min_year = int(existing["year"].min()) if "year" in existing.columns and not existing.empty else 9999
        max_year = int(existing["year"].max()) if "year" in existing.columns and not existing.empty else 0
        if min_year <= 2000 and max_year >= 2026:
            return existing

    frame = _bootstrap_monthly_dataset()
    frame.to_csv(MONTHLY_DATA_PATH, index=False)
    build_upload_template(frame)
    return frame


def build_upload_template(frame: pd.DataFrame | None = None) -> None:
    UPLOAD_TEMPLATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    if frame is None:
        frame = _bootstrap_monthly_dataset()
    sample = frame.head(3).copy()
    columns = [
        "district",
        "year",
        "month",
        "incident_count",
        "murder_cases",
        "women_safety_cases",
        "sexual_offence_cases",
        "cyber_crime_cases",
        "property_crime_cases",
        "economic_offence_cases",
        "arrests_made",
        "charge_sheet_rate",
    ]
    sample[columns].to_csv(UPLOAD_TEMPLATE_PATH, index=False)


def load_monthly_dataset() -> pd.DataFrame:
    frame = ensure_monthly_dataset().copy()
    frame["month_start"] = pd.to_datetime(frame["month_start"])
    return frame


def _normalize_upload_frame(frame: pd.DataFrame) -> pd.DataFrame:
    working = frame.copy()
    working.columns = [str(column).strip().lower() for column in working.columns]
    if "district" not in working.columns or "year" not in working.columns or "month" not in working.columns:
        raise ValueError("Upload must include district, year, and month columns.")

    if "incident_count" not in working.columns:
        derived = None
        for candidate in ["total_incidents", "incidents", "registered_cases"]:
            if candidate in working.columns:
                derived = candidate
                break
        if derived is None:
            raise ValueError("Upload must include incident_count or an equivalent total incident column.")
        working["incident_count"] = working[derived]

    for column in REQUIRED_UPLOAD_COLUMNS:
        if column not in working.columns:
            if column == "charge_sheet_rate":
                working[column] = 0.72
            elif column in {"district", "year", "month"}:
                continue
            else:
                working[column] = 0

    working["district"] = working["district"].astype(str).str.strip().str.title()
    working["year"] = working["year"].astype(int)
    working["month"] = working["month"].astype(int)
    working["incident_count"] = working["incident_count"].astype(int)

    for column in [value for value in REQUIRED_UPLOAD_COLUMNS if value not in {"district", "year", "month", "charge_sheet_rate"}]:
        working[column] = working[column].fillna(0).astype(int)

    working["charge_sheet_rate"] = working["charge_sheet_rate"].fillna(0.72).astype(float).clip(0.0, 1.0)
    working["month_start"] = pd.to_datetime(
        working["year"].astype(str) + "-" + working["month"].astype(str).str.zfill(2) + "-01"
    )
    working["month_label"] = working["month_start"].dt.strftime("%b %Y")

    district_meta = _district_frame()[["district", "lat", "lon"]].rename(columns={"lat": "latitude", "lon": "longitude"})
    working = working.merge(district_meta, on="district", how="left")
    working["latitude"] = working["latitude"].fillna(11.1271)
    working["longitude"] = working["longitude"].fillna(78.6569)

    working["festival_pressure_index"] = (55 + (working["month"].isin([1, 4, 8, 10, 11]).astype(int) * 12)).astype(int)
    working["monsoon_pressure_index"] = (42 + (working["month"].isin([10, 11, 12]).astype(int) * 16)).astype(int)
    working["tourism_pressure_index"] = 48
    working["cyber_pressure_index"] = (working["cyber_crime_cases"] * 2 + 24).astype(int)
    working["women_safety_pressure_index"] = (working["women_safety_cases"] + 20).astype(int)
    working["policing_index"] = 62
    working["trend_delta"] = working.groupby("district")["incident_count"].diff().fillna(0).astype(int)
    working["real_time_status"] = "uploaded_official"
    working["source_type"] = "official_upload"
    district_thresholds = working.groupby("district")["incident_count"].transform(lambda series: series.quantile(0.72) if len(series) > 1 else series.max())
    working["high_risk_month"] = (working["incident_count"] >= district_thresholds).astype(int)
    working["next_month_incident_count"] = (
        working.groupby("district")["incident_count"].shift(-1).fillna(working["incident_count"]).round().astype(int)
    )
    working["month_key"] = working["year"] * 100 + working["month"]

    ordered_columns = [
        "district",
        "year",
        "month",
        "month_label",
        "month_start",
        "latitude",
        "longitude",
        "incident_count",
        "arrests_made",
        "charge_sheet_rate",
        "festival_pressure_index",
        "monsoon_pressure_index",
        "tourism_pressure_index",
        "cyber_pressure_index",
        "women_safety_pressure_index",
        "policing_index",
        "trend_delta",
        "murder_cases",
        "attempt_to_murder_cases",
        "women_safety_cases",
        "sexual_offence_cases",
        "cyber_crime_cases",
        "property_crime_cases",
        "economic_offence_cases",
        "real_time_status",
        "source_type",
        "high_risk_month",
        "next_month_incident_count",
        "month_key",
    ]
    return working[ordered_columns].sort_values(["district", "year", "month"]).reset_index(drop=True)


def save_official_upload(filename: str, content: bytes) -> dict[str, Any]:
    uploaded = pd.read_csv(BytesIO(content))
    normalized = _normalize_upload_frame(uploaded)
    OFFICIAL_UPLOAD_PATH.parent.mkdir(parents=True, exist_ok=True)
    normalized.to_csv(OFFICIAL_UPLOAD_PATH, index=False)

    metadata = {
        "source_mode": "official_upload",
        "file_name": filename,
        "uploaded_rows": int(normalized.shape[0]),
        "district_count": int(normalized["district"].nunique()),
        "min_year": int(normalized["year"].min()),
        "max_year": int(normalized["year"].max()),
        "latest_month": normalized.sort_values("month_start").iloc[-1]["month_label"],
    }
    OFFICIAL_UPLOAD_METADATA_PATH.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata


def load_exact_month_source() -> pd.DataFrame:
    if OFFICIAL_UPLOAD_PATH.exists():
        frame = pd.read_csv(OFFICIAL_UPLOAD_PATH)
        frame["month_start"] = pd.to_datetime(frame["month_start"])
        return frame
    frame = load_monthly_dataset().copy()
    frame["source_type"] = "generated_lab"
    return frame


def source_metadata() -> dict[str, Any]:
    if OFFICIAL_UPLOAD_METADATA_PATH.exists():
        return json.loads(OFFICIAL_UPLOAD_METADATA_PATH.read_text(encoding="utf-8"))
    frame = load_monthly_dataset()
    return {
        "source_mode": "generated_lab",
        "file_name": "tamil_nadu_monthly_crime_lab.csv",
        "uploaded_rows": int(frame.shape[0]),
        "district_count": int(frame["district"].nunique()),
        "min_year": int(frame["year"].min()),
        "max_year": int(frame["year"].max()),
        "latest_month": frame.sort_values("month_start").iloc[-1]["month_label"],
    }


def list_districts(frame: pd.DataFrame) -> list[dict[str, Any]]:
    meta = _district_frame()[["district", "lat", "lon", "aliases"]].copy()
    counts = frame.groupby("district").size().rename("months_covered")
    latest = frame.sort_values("month_start").groupby("district").tail(1)[["district", "incident_count", "month_label"]]
    merged = meta.merge(counts, on="district", how="left").merge(latest, on="district", how="left")
    return merged.to_dict(orient="records")


def resolve_district(query: str) -> DistrictMatch | None:
    cleaned = (query or "").strip().lower()
    if not cleaned:
        return None
    for item in DISTRICTS:
        if cleaned == item["district"].lower() or cleaned in item["aliases"]:
            return DistrictMatch(item["district"], item["lat"], item["lon"])
    for item in DISTRICTS:
        haystack = [item["district"].lower(), *item["aliases"]]
        if any(cleaned in candidate for candidate in haystack):
            return DistrictMatch(item["district"], item["lat"], item["lon"])
    return None


def district_month_series(frame: pd.DataFrame, district: str) -> list[dict[str, Any]]:
    district_frame = frame[frame["district"] == district].sort_values("month_start")
    return district_frame[[
        "month_label",
        "incident_count",
        "murder_cases",
        "women_safety_cases",
        "sexual_offence_cases",
        "cyber_crime_cases",
        "property_crime_cases",
        "economic_offence_cases",
        "high_risk_month",
    ]].to_dict(orient="records")


def latest_month_snapshot(frame: pd.DataFrame, district: str) -> dict[str, Any]:
    district_frame = frame[frame["district"] == district].sort_values("month_start")
    if district_frame.empty:
        return {}
    latest = district_frame.iloc[-1].to_dict()
    latest["district"] = district
    latest["description"] = (
        f"{district} recorded {int(latest['incident_count'])} registered incidents in {latest['month_label']}. "
        f"Women and child safety cases were {int(latest['women_safety_cases'])}, "
        f"cyber complaints were {int(latest['cyber_crime_cases'])}, and murders were {int(latest['murder_cases'])}."
    )
    return latest


def district_month_detail(frame: pd.DataFrame, district: str, year: int, month: int) -> dict[str, Any]:
    district_frame = frame[(frame["district"] == district) & (frame["year"] == year) & (frame["month"] == month)]
    if district_frame.empty:
        return {}
    detail = district_frame.iloc[0].to_dict()
    detail["narrative"] = (
        f"In {detail['month_label']}, {district} registered {int(detail['incident_count'])} incidents. "
        f"Property crime stood at {int(detail['property_crime_cases'])}, women safety complaints at {int(detail['women_safety_cases'])}, "
        f"and cyber crime at {int(detail['cyber_crime_cases'])}. Charge sheet rate was {float(detail['charge_sheet_rate']):.1%}."
    )
    return detail


def exact_month_records(frame: pd.DataFrame, year: int, month: int, district: str | None = None) -> list[dict[str, Any]]:
    working = frame[(frame["year"] == year) & (frame["month"] == month)].copy()
    if district:
        working = working[working["district"].str.lower() == district.strip().lower()]
    if working.empty:
        return []
    columns = [
        "district",
        "month_label",
        "incident_count",
        "murder_cases",
        "attempt_to_murder_cases",
        "women_safety_cases",
        "sexual_offence_cases",
        "cyber_crime_cases",
        "property_crime_cases",
        "economic_offence_cases",
        "arrests_made",
        "charge_sheet_rate",
        "source_type",
    ]
    return working.sort_values(["incident_count", "district"], ascending=[False, True])[columns].to_dict(orient="records")


def district_map_points(frame: pd.DataFrame) -> list[dict[str, Any]]:
    latest = frame.sort_values("month_start").groupby("district").tail(1)
    merged = latest.merge(_district_frame()[["district", "aliases"]], on="district", how="left")
    return merged[["district", "latitude", "longitude", "incident_count", "month_label", "aliases"]].rename(
        columns={"latitude": "lat", "longitude": "lon"}
    ).to_dict(orient="records")


def overview_metrics(frame: pd.DataFrame) -> dict[str, Any]:
    latest_month = frame["month_start"].max()
    current = frame[frame["month_start"] == latest_month]
    return {
        "district_count": int(frame["district"].nunique()),
        "months_covered": int(frame[["year", "month"]].drop_duplicates().shape[0]),
        "latest_month": latest_month.strftime("%b %Y"),
        "current_incidents": int(current["incident_count"].sum()),
        "current_high_risk_districts": int(current["high_risk_month"].sum()),
        "current_women_safety_cases": int(current["women_safety_cases"].sum()),
        "current_cyber_cases": int(current["cyber_crime_cases"].sum()),
    }


def model_features(frame: pd.DataFrame) -> pd.DataFrame:
    working = frame.copy()
    district_codes = {name: index for index, name in enumerate(sorted(working["district"].unique()))}
    working["district_code"] = working["district"].map(district_codes)
    return working[[
        "district_code",
        "year",
        "month",
        "incident_count",
        "arrests_made",
        "charge_sheet_rate",
        "festival_pressure_index",
        "monsoon_pressure_index",
        "tourism_pressure_index",
        "cyber_pressure_index",
        "women_safety_pressure_index",
        "policing_index",
        "trend_delta",
        *CRIME_COLUMNS,
    ]]
