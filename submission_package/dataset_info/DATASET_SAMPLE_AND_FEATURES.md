# Dataset Sample Format

The dataset is stored as CSV files. A representative row contains fields similar to:

```text
city,timestamp,latitude,longitude,zone,crime_type,severity,weather,population_density,risk_score,hotspot_label,hour,day_of_week,month
Bengaluru,2022-01-01 00:10:00,12.970123,77.593456,Downtown,Theft,High,Clear,12000,0.7421,1,0,5,1
```

## Feature Categories

### Spatial Features

- `latitude`
- `longitude`
- `zone`
- `city`

### Temporal Features

- `timestamp`
- `hour`
- `day_of_week`
- `month`

### Contextual Features

- `crime_type`
- `weather`
- `population_density`

### Target and Risk Features

- `risk_score`
- `severity`
- `hotspot_label`

## Training Features

The model uses the following features:

```text
latitude
longitude
hour
day_of_week
month
crime_type
weather
population_density
```

## Target Label

```text
hotspot_label
```

## Dataset Generation Command

```powershell
.\.venv\Scripts\python.exe scripts\generate_synthetic_data.py --rows 50000
```

## Training Command

```powershell
.\.venv\Scripts\python.exe scripts\train_model.py
```
