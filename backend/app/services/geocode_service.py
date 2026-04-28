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
        if not query or len(query) < 3:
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
