# Viva / Demo Flow (10-12 minutes)

1. Introduce the problem and why hotspot prediction matters.
2. Show architecture (data -> model -> API -> dashboard).
3. Explain synthetic data design and risk assumptions.
4. Present model metrics from `model_report.json`.
5. Demo `/api/predict` with sample input.
6. Show map hotspots and hourly trend chart.
7. Discuss limitations and roadmap.

# Key Technical Talking Points

- Why Random Forest was selected (robust, interpretable importance, strong baseline)
- How spatio-temporal features influence risk
- Why synthetic data was necessary and how realism was injected
- Production readiness via FastAPI and Docker
