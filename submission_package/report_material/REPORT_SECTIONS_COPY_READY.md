# Copy-Ready Report Sections

## Title

AI-Driven Crime Hotspot Prediction and Forecasting Dashboard

## Abstract

This project presents an AI-driven crime hotspot prediction and forecasting system designed to identify high-risk crime-prone regions using spatio-temporal and contextual crime features. The system uses a synthetic crime incident dataset containing geolocation, timestamp, crime category, weather, population density, severity, and hotspot labels. A machine learning model is trained to predict hotspot probability, and the results are served through a FastAPI backend and an interactive web dashboard. The dashboard provides hotspot maps, city-based prediction, model performance charts, result analysis charts, recent incidents, forecast summaries, and projected zone ranking. The system demonstrates how artificial intelligence and data visualization can support proactive decision-making for urban safety and resource planning.

## Problem Statement

Crime patterns are influenced by geography, time, population density, environmental conditions, and type of crime. Traditional crime analysis is often reactive and depends on manual inspection of past incidents. There is a need for a proactive system that can analyze historical incident patterns, identify hotspot-prone locations, and support decision-making through interpretable dashboards. This project addresses the problem by developing an AI-based crime hotspot prediction and forecasting dashboard that can estimate risk levels and visualize crime intelligence for planning purposes.

## Objectives

- To generate a structured synthetic crime incident dataset suitable for hotspot prediction.
- To preprocess crime data and extract spatial, temporal, and contextual features.
- To train a machine learning model for hotspot classification.
- To provide city/area-based prediction using location name and geocoding.
- To build an interactive dashboard for hotspot visualization and analysis.
- To provide result analysis and performance analysis charts for academic evaluation.
- To add a forecasting summary for projected incidents and zone ranking.
- To package the project for local execution and deployment.

## Scope

The project focuses on a prototype-level AI crime hotspot intelligence system. It includes dataset generation, machine learning model training, API development, geocoding support, dashboard visualization, and performance analysis. Since the dataset is synthetic, the system is intended for academic demonstration and research prototyping rather than real-world policing decisions.

## Proposed System

The proposed system contains four major layers:

1. Data Layer: Synthetic crime data generation and processed dataset storage.
2. Machine Learning Layer: Model training, evaluation, and saved model artifact.
3. Backend Layer: FastAPI services for prediction, hotspot analytics, forecasting, geocoding, and dashboard APIs.
4. Frontend Layer: Interactive dashboard with map visualization, prediction form, analytics charts, forecasting summary, and performance metrics.

## Methodology

The methodology begins with synthetic data generation. Crime incidents are simulated using hotspot centers, temporal factors, weather conditions, population density, and crime-type effects. The target label `hotspot_label` is generated based on a computed risk score. The processed dataset includes time-derived features such as hour, day of week, and month.

A Random Forest classifier is trained using numerical and categorical features. Numerical features are standardized, and categorical features are one-hot encoded. The model is evaluated using accuracy, ROC-AUC, precision, recall, and F1-score. The trained model is saved as a Joblib artifact and loaded by the backend for real-time prediction.

The backend is implemented using FastAPI. It exposes endpoints for prediction, dashboard insights, hotspot points, crime records, location resolution, and forecasting. The frontend is implemented using HTML, CSS, JavaScript, Leaflet.js, and Chart.js. The dashboard provides a clear visual interface for map-based hotspot analysis, city-based prediction, result analysis, performance metrics, and forecast summaries.

## Model Used

The project uses a Random Forest classifier. Random Forest was selected because it is robust, handles nonlinear patterns, supports mixed feature types after preprocessing, and provides strong baseline performance for classification tasks.

## Features Used for Prediction

- Latitude
- Longitude
- Hour
- Day of week
- Month
- Crime type
- Weather
- Population density

## Evaluation Metrics

The model is evaluated using:

- Accuracy
- ROC-AUC
- Precision
- Recall
- F1-score
- Class support

## Results Summary

The trained model achieved strong performance on the synthetic test dataset. The model report includes the following key metrics:

- Accuracy: approximately 90.76%
- ROC-AUC: approximately 94.68%
- Weighted F1-score: approximately 90.74%

These results indicate that the model is able to classify hotspot and non-hotspot records effectively within the synthetic dataset environment.

## Dashboard Modules

The dashboard includes:

- City hotspot map
- Quick prediction by city/area name
- KPI cards for incident and model statistics
- Hourly hotspot pattern chart
- Crime type distribution chart
- Top risk zones table
- Recent incidents table
- Forecasting dashboard summary
- Chart section with test screenshots
- Result analysis charts
- Performance analysis charts
- Performance metrics breakdown
- Class support distribution

## Limitations

- The dataset is synthetic and not sourced from official police records.
- Real-world prediction accuracy cannot be claimed without real crime data validation.
- Forecasting is based on trend and summary logic, not a dedicated advanced time-series model.
- Geocoding depends on internet availability unless coordinates are entered manually or cached.
- Ethical, legal, and privacy concerns must be considered before any real-world deployment.

## Future Scope

- Integrate official city-level open crime datasets.
- Add advanced forecasting models such as ARIMA, Prophet, LSTM, or Temporal Fusion Transformers.
- Add model explainability using SHAP or feature importance visualization.
- Add authentication and role-based access control.
- Add export options for PDF and CSV reports.
- Add real-time alerting for high-risk zones.
- Improve deployment with production-ready hosting, monitoring, and logging.

## Conclusion

This project successfully demonstrates an end-to-end AI-driven crime hotspot prediction and forecasting system. It combines synthetic data generation, machine learning, API development, geocoding, and interactive dashboard visualization. The system provides useful academic evidence of how AI and data analytics can support proactive crime analysis and decision-making. Although the current system is based on synthetic data, it provides a strong foundation for future work using real-world datasets.
