# Methodology and Architecture

## System Architecture

```text
Synthetic Data Generator
        ↓
Raw Dataset CSV
        ↓
Preprocessing + Feature Engineering
        ↓
Random Forest Model Training
        ↓
Saved Model + Evaluation Report
        ↓
FastAPI Backend Services
        ↓
Interactive Dashboard
```

## Workflow

1. Generate synthetic crime incident dataset.
2. Extract time-based features from timestamp.
3. Split dataset into training and testing subsets.
4. Preprocess numerical and categorical features.
5. Train Random Forest classifier.
6. Evaluate model using classification metrics.
7. Save trained model and model report.
8. Load dataset and model in FastAPI startup.
9. Serve prediction, analytics, forecasting, and location APIs.
10. Render user dashboard using Leaflet.js and Chart.js.

## Backend Architecture

```text
main.py
  ├── Loads dataset
  ├── Loads trained model
  ├── Loads geocoder
  ├── Serves dashboard pages
  └── Includes API routes

api.py
  ├── /api/predict
  ├── /api/insights
  ├── /api/hotspots
  ├── /api/crimes
  ├── /api/locations
  ├── /api/resolve-location
  ├── /api/forecast/options
  └── /api/forecast/overview
```

## Frontend Architecture

```text
index.html
  ├── Dashboard structure
  ├── Map section
  ├── Prediction form
  ├── Analytics charts
  ├── Forecasting section
  └── Chart/report section

styles.css
  ├── Layout and theme
  ├── Cards, panels, tables
  ├── Forecast UI
  └── Chart section UI

app.js
  ├── Fetches API data
  ├── Renders map markers
  ├── Handles prediction form
  ├── Renders analytics charts
  ├── Renders forecasting summary
  └── Renders report charts
```

## Model Pipeline

```text
Input Features:
latitude, longitude, hour, day_of_week, month, crime_type, weather, population_density

Preprocessing:
- StandardScaler for numerical features
- OneHotEncoder for categorical features

Model:
RandomForestClassifier

Output:
hotspot_probability, hotspot_prediction, severity_band
```

## Prediction Flow

```text
User enters city/area name
        ↓
Frontend sends prediction request
        ↓
Backend resolves location to latitude/longitude
        ↓
Model predicts hotspot probability
        ↓
Dashboard displays probability, class, severity, and map pin
```

## Forecasting Flow

```text
Dashboard requests forecast overview
        ↓
Backend calculates recent daily incident trend
        ↓
Backend estimates projected incidents and risk
        ↓
Dashboard shows forecast KPIs and zone ranking
```
