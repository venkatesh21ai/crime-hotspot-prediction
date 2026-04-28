# Dataset Description

## Dataset Name

Synthetic Crime Incident Dataset for AI-Driven Crime Hotspot Prediction

## Dataset Location

```text
data/raw/crime_incidents_synthetic.csv
data/processed/crime_incidents_processed.csv
```

## Dataset Type

Synthetic, project-generated dataset. It was generated because no verified official crime dataset was provided for the semester project. The dataset simulates realistic crime incidents with geospatial, temporal, contextual, and risk-based features.

## Dataset Size

- Raw dataset: 50,000 crime incident records
- Processed dataset: 50,000 records with additional time-derived features

## Main Columns

| Column | Description |
|---|---|
| `city` | City name used in the synthetic simulation |
| `timestamp` | Date and time of the incident |
| `latitude` | Latitude coordinate of the incident |
| `longitude` | Longitude coordinate of the incident |
| `zone` | Synthetic city zone such as Downtown, Market Belt, Transit Hub, Industrial Edge |
| `crime_type` | Crime category such as Theft, Burglary, Assault, Robbery, Fraud, Vandalism, Cybercrime |
| `severity` | Severity class such as Low, Medium, High, Critical |
| `weather` | Weather condition during the simulated incident |
| `population_density` | Population density value for the area |
| `risk_score` | Continuous risk score generated from contextual and spatial factors |
| `hotspot_label` | Binary target label: 1 for hotspot, 0 for non-hotspot |
| `hour` | Extracted hour from timestamp, available in processed dataset |
| `day_of_week` | Extracted weekday value, available in processed dataset |
| `month` | Extracted month value, available in processed dataset |

## Target Variable

The model predicts `hotspot_label`.

```text
0 = Non-hotspot / lower-risk incident
1 = Hotspot / high-risk incident
```

## Synthetic Data Generation Logic

The dataset was generated using spatial hotspot centers and contextual risk assumptions. Risk increases based on factors such as:

- Incident location proximity to hotspot centers
- Night hours
- Weekend effects
- Rainy or stormy weather
- Crime type severity
- Population density

## Why Synthetic Data Was Used

Synthetic data was selected because the project needed a complete end-to-end working system without depending on unavailable or restricted police datasets. This approach supports repeatable experimentation, controlled feature design, and safe academic demonstration.

## Dataset Limitations

- The dataset is not an official police dataset.
- Real-world city-level accuracy cannot be claimed.
- The system should be described as a working academic prototype.
- Future work can include official open crime data integration.
