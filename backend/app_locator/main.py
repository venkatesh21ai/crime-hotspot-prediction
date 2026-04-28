from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from backend.app_locator.config import STATIC_DIR, TEMPLATES_DIR
from backend.app_locator.routes.api import router as locator_router
from backend.app_locator.services.location_service import load_location_records

app = FastAPI(
    title="Tamil Nadu Exact Crime Location Explorer",
    description="Standalone village and area-level crime location explorer added without changing the existing apps.",
    version="1.0.0",
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


@app.on_event("startup")
def startup_event() -> None:
    app.state.location_records = load_location_records()


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("exact_location.html", {"request": request})


app.include_router(locator_router)
