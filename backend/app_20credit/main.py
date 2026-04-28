from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from backend.app_20credit.config import STATIC_DIR, TEMPLATES_DIR
from backend.app_20credit.routes.research_api import router as research_router
from backend.app_20credit.services.research_data_service import ensure_monthly_dataset, load_exact_month_source, load_monthly_dataset
from backend.app_20credit.services.research_model_service import ResearchModelService

BASE_DIR = Path(__file__).resolve().parents[2]

app = FastAPI(
    title="Tamil Nadu Crime Intelligence Research Extension",
    description="Separate 20-credit research and real-time extension module built alongside the existing demo app.",
    version="1.0.0",
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))
model_service = ResearchModelService()


@app.on_event("startup")
def startup_event() -> None:
    ensure_monthly_dataset()
    app.state.monthly_frame = load_monthly_dataset()
    app.state.exact_month_frame = load_exact_month_source()
    model_service.ensure_bundle()


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("research.html", {"request": request})


app.include_router(research_router)
