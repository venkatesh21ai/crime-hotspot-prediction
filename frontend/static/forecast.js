const zoneSelect = document.getElementById("forecastZone");
const crimeTypeSelect = document.getElementById("forecastCrimeType");
const horizonSelect = document.getElementById("forecastHorizon");
const refreshButton = document.getElementById("forecastRefresh");
const forecastStats = document.getElementById("forecastStats");
const forecastSummary = document.getElementById("forecastSummary");
const zoneTable = document.querySelector("#forecastZoneTable tbody");

let incidentChart;
let hotspotChart;

function safeNum(value) {
  return Number(value || 0);
}

function renderStats(summary, series) {
  const peakDay = summary.peak_forecast_day;
  const cards = [
    {
      label: "Projected Incidents",
      value: safeNum(summary.total_projected_incidents).toFixed(1),
      subtext: `Next ${series.filters.horizon_days} days`,
    },
    {
      label: "Average Confidence",
      value: `${(safeNum(summary.average_confidence) * 100).toFixed(1)}%`,
      subtext: "Forecast confidence envelope",
    },
    {
      label: "Peak Hotspot Rate",
      value: peakDay ? `${(safeNum(peakDay.predicted_hotspot_rate) * 100).toFixed(1)}%` : "0.0%",
      subtext: peakDay ? peakDay.date : "No forecast",
    },
    {
      label: "Average Forecast Risk",
      value: `${(average(series.forecast.map((item) => item.predicted_avg_risk)) * 100).toFixed(1)}%`,
      subtext: "Expected risk level",
    },
  ];

  forecastStats.innerHTML = cards
    .map(
      (card) =>
        `<article class="stat-card"><div class="stat-label">${card.label}</div><div class="stat-value">${card.value}</div><div class="stat-subtext">${card.subtext}</div></article>`
    )
    .join("");
}

function average(values) {
  if (!values.length) return 0;
  return values.reduce((sum, value) => sum + safeNum(value), 0) / values.length;
}

function renderSummary(summary, series) {
  const peakDay = summary.peak_forecast_day;
  forecastSummary.innerHTML = `
    <div class="summary-card">
      <strong>Model Assumption</strong>
      <p>${series.model_notes}</p>
    </div>
    <div class="summary-card">
      <strong>Peak Forecast Window</strong>
      <p>${peakDay ? `${peakDay.date} with ${peakDay.predicted_incidents} projected incidents and ${(peakDay.predicted_hotspot_rate * 100).toFixed(1)}% hotspot rate.` : "No forecast available."}</p>
    </div>
    <div class="summary-card">
      <strong>Current Scope</strong>
      <p>Zone: ${series.filters.zone || "All Zones"} | Crime Type: ${series.filters.crime_type || "All Types"} | Horizon: ${series.filters.horizon_days} days</p>
    </div>
  `;
}

function renderZoneTable(rows) {
  zoneTable.innerHTML = rows
    .map(
      (row) =>
        `<tr><td>${row.zone}</td><td>${safeNum(row.projected_incidents).toFixed(1)}</td><td>${(safeNum(row.projected_hotspot_rate) * 100).toFixed(1)}%</td><td>${(safeNum(row.projected_avg_risk) * 100).toFixed(1)}%</td></tr>`
    )
    .join("");
}

function renderCharts(series) {
  const history = series.history || [];
  const forecast = series.forecast || [];
  const historyLabels = history.map((item) => item.date);
  const forecastLabels = forecast.map((item) => item.date);

  if (incidentChart) incidentChart.destroy();
  if (hotspotChart) hotspotChart.destroy();

  incidentChart = new Chart(document.getElementById("incidentForecastChart"), {
    type: "line",
    data: {
      labels: [...historyLabels, ...forecastLabels],
      datasets: [
        {
          label: "Historical Incidents",
          data: [...history.map((item) => item.incidents), ...forecast.map(() => null)],
          borderColor: "#1348c9",
          backgroundColor: "rgba(19, 72, 201, 0.14)",
          tension: 0.28,
          fill: true,
        },
        {
          label: "Projected Incidents",
          data: [...history.map(() => null), ...forecast.map((item) => item.predicted_incidents)],
          borderColor: "#ef6a45",
          backgroundColor: "rgba(239, 106, 69, 0.18)",
          borderDash: [8, 5],
          tension: 0.28,
          fill: true,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
    },
  });

  hotspotChart = new Chart(document.getElementById("hotspotForecastChart"), {
    type: "bar",
    data: {
      labels: forecastLabels,
      datasets: [
        {
          label: "Projected Hotspot Rate",
          data: forecast.map((item) => item.predicted_hotspot_rate),
          backgroundColor: forecast.map((item) => (item.predicted_hotspot_rate >= 0.7 ? "#ef6a45" : item.predicted_hotspot_rate >= 0.5 ? "#1348c9" : "#0b8f76")),
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        y: {
          min: 0,
          max: 1,
        },
      },
    },
  });
}

async function loadOptions() {
  const res = await fetch("/api/forecast/options");
  if (!res.ok) return;
  const data = await res.json();

  zoneSelect.innerHTML = `<option value="">All Zones</option>${data.zones.map((item) => `<option value="${item}">${item}</option>`).join("")}`;
  crimeTypeSelect.innerHTML = `<option value="">All Types</option>${data.crime_types.map((item) => `<option value="${item}">${item}</option>`).join("")}`;
}

async function loadForecast() {
  const params = new URLSearchParams();
  params.set("horizon_days", horizonSelect.value);
  if (zoneSelect.value) params.set("zone", zoneSelect.value);
  if (crimeTypeSelect.value) params.set("crime_type", crimeTypeSelect.value);

  const res = await fetch(`/api/forecast/overview?${params.toString()}`);
  if (!res.ok) {
    throw new Error("Failed to load forecast data");
  }

  const payload = await res.json();
  renderStats(payload.summary, payload.series);
  renderSummary(payload.summary, payload.series);
  renderZoneTable(payload.zone_ranking || []);
  renderCharts(payload.series);
}

refreshButton.addEventListener("click", () => {
  loadForecast().catch((error) => {
    console.error(error);
    forecastSummary.innerHTML = `<div class="summary-card"><strong>Forecast load failed</strong><p>Check backend status and retry.</p></div>`;
  });
});

Promise.all([loadOptions(), loadForecast()]).catch((error) => {
  console.error(error);
  forecastSummary.innerHTML = `<div class="summary-card"><strong>Forecast load failed</strong><p>Check backend status and retry.</p></div>`;
});
