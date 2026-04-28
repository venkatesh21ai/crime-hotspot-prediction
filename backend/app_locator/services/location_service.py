from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from backend.app_20credit.config import DISTRICTS
from backend.app_locator.config import DATA_PATH

CRIME_TYPES = [
    "Murder",
    "Robbery",
    "Chain Snatching",
    "Women Safety Complaint",
    "Cyber Fraud",
    "Property Dispute Assault",
    "Vehicle Theft",
    "Sexual Offence",
    "Attempt to Murder",
    "Financial Cheating",
]

TIME_SLOTS = [
    "06:15 AM",
    "08:40 AM",
    "11:30 AM",
    "02:10 PM",
    "05:45 PM",
    "08:20 PM",
    "10:35 PM",
]

LOCALITY_SUFFIXES = [
    "Main Road",
    "Bus Stand",
    "Market Street",
    "Railway Gate",
    "Lake Area",
    "Old Town",
    "New Colony",
    "Temple Street",
    "North Street",
    "South Street",
]


def _seed(text: str) -> int:
    return sum(ord(char) for char in text)


def _build_records() -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for district_info in DISTRICTS:
        district = district_info["district"]
        base_lat = district_info["lat"]
        base_lon = district_info["lon"]
        aliases = district_info["aliases"][:]
        base_places = [district, *[alias.title() for alias in aliases], f"{district} Town", f"{district} Rural"]
        seen = set()
        expanded_places: list[str] = []
        for place in base_places:
            cleaned = place.strip()
            if cleaned.lower() in seen:
                continue
            seen.add(cleaned.lower())
            expanded_places.append(cleaned)
        while len(expanded_places) < 10:
            suffix = LOCALITY_SUFFIXES[len(expanded_places) % len(LOCALITY_SUFFIXES)]
            expanded_places.append(f"{district} {suffix}")

        district_seed = _seed(district)
        for index, place in enumerate(expanded_places[:10]):
            incident_seed = district_seed + (index * 17)
            lat_offset = (((incident_seed % 9) - 4) * 0.012)
            lon_offset = ((((incident_seed // 3) % 9) - 4) * 0.012)
            month = (index % 12) + 1
            day = ((incident_seed % 23) + 1)
            year = 2026 if index < 4 else 2025 if index < 7 else 2024
            crime_type = CRIME_TYPES[index % len(CRIME_TYPES)]
            description = (
                f"{crime_type} complaint registered near {place}, {district}. "
                f"Police response covered the exact locality and surrounding access roads."
            )
            records.append(
                {
                    "record_id": f"{district.lower().replace(' ', '-')}-{index + 1}",
                    "district": district,
                    "area_name": place,
                    "incident_date": f"{year}-{month:02d}-{day:02d}",
                    "incident_time": TIME_SLOTS[index % len(TIME_SLOTS)],
                    "crime_type": crime_type,
                    "description": description,
                    "latitude": round(base_lat + lat_offset, 6),
                    "longitude": round(base_lon + lon_offset, 6),
                    "source_note": "Structured location layer for exact area-level demonstration.",
                }
            )
    return records


def load_location_records() -> list[dict[str, Any]]:
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DATA_PATH.exists():
        return json.loads(DATA_PATH.read_text(encoding="utf-8"))
    records = _build_records()
    DATA_PATH.write_text(json.dumps(records, indent=2), encoding="utf-8")
    return records


def _match_score(record: dict[str, Any], query: str) -> int:
    q = query.lower()
    area = record["area_name"].lower()
    district = record["district"].lower()
    if q == area:
        return 100
    if q == district:
        return 90
    if q in area:
        return 70
    if q in district:
        return 60
    return 0


def search_incidents(records: list[dict[str, Any]], q: str, limit: int = 25) -> list[dict[str, Any]]:
    query = (q or "").strip().lower()
    matches = [record | {"_score": _match_score(record, query)} for record in records if _match_score(record, query) > 0]
    matches.sort(key=lambda item: (item["_score"], item["incident_date"]), reverse=True)
    return [{key: value for key, value in record.items() if key != "_score"} for record in matches[:limit]]


def area_suggestions(records: list[dict[str, Any]], q: str, limit: int = 12) -> list[str]:
    query = (q or "").strip().lower()
    if not query:
        return []
    suggestions: list[str] = []
    seen: set[str] = set()
    for record in records:
        for candidate in [record["area_name"], record["district"]]:
            lowered = candidate.lower()
            if query in lowered and lowered not in seen:
                seen.add(lowered)
                suggestions.append(candidate)
            if len(suggestions) >= limit:
                return suggestions
    return suggestions


def resolve_query(records: list[dict[str, Any]], q: str) -> dict[str, Any]:
    matches = search_incidents(records, q=q, limit=1)
    if not matches:
        return {}
    top = matches[0]
    return {
        "district": top["district"],
        "area_name": top["area_name"],
        "lat": top["latitude"],
        "lon": top["longitude"],
        "crime_type": top["crime_type"],
    }


def map_points(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "record_id": record["record_id"],
            "district": record["district"],
            "area_name": record["area_name"],
            "lat": record["latitude"],
            "lon": record["longitude"],
            "crime_type": record["crime_type"],
            "incident_date": record["incident_date"],
        }
        for record in records
    ]


def district_overview(records: list[dict[str, Any]], q: str) -> dict[str, Any]:
    incidents = search_incidents(records, q=q, limit=100)
    if not incidents:
        return {}
    district = incidents[0]["district"]
    district_rows = [item for item in records if item["district"].lower() == district.lower()]
    return {
        "district": district,
        "incident_count": len(district_rows),
        "areas_covered": len({item["area_name"] for item in district_rows}),
        "latest_incident": max(item["incident_date"] for item in district_rows),
        "top_crime_type": max(
            {crime: sum(1 for item in district_rows if item["crime_type"] == crime) for crime in {item["crime_type"] for item in district_rows}}.items(),
            key=lambda item: item[1],
        )[0],
    }
