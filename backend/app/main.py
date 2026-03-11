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
