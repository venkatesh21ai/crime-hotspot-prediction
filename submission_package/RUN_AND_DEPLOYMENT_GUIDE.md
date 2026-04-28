# Run and Deployment Guide

## Local Run

```powershell
cd "C:\Users\venka\OneDrive\Desktop\ai crime"
.\run_app.ps1
```

Open:

```text
http://127.0.0.1:8000
```

## First-Time Setup

```powershell
cd "C:\Users\venka\OneDrive\Desktop\ai crime"
.\setup.ps1
```

This creates the virtual environment, installs requirements, generates the synthetic dataset, and trains the model.

## Retrain Model

```powershell
.\retrain.ps1
```

This regenerates synthetic crime data and trains a fresh model.

## Docker Deployment

```powershell
docker compose up --build
```

Open:

```text
http://127.0.0.1:8000
```

## Main API Endpoints

```text
GET  /                         Main dashboard
GET  /forecast                 Standalone forecast dashboard
GET  /api/health               Health check
GET  /api/insights             Dashboard analytics
GET  /api/hotspots             Hotspot map points
GET  /api/crimes               Recent/filtered crime incidents
GET  /api/locations            Location suggestions
GET  /api/resolve-location     Resolve city/area to coordinates
POST /api/predict              Predict hotspot probability
GET  /api/forecast/options     Forecast filter options
GET  /api/forecast/overview    Forecast summary and zone ranking
```
