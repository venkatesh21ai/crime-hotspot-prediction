const statsCards = document.getElementById("statsCards");
const zoneTable = document.querySelector("#zoneTable tbody");
const incidentTable = document.querySelector("#incidentTable tbody");
const forecastZoneTable = document.querySelector("#forecastZoneTable tbody");
const predictForm = document.getElementById("predictForm");
const predictResult = document.getElementById("predictResult");
const modelMeta = document.getElementById("modelMeta");
const topNFilter = document.getElementById("topNFilter");
const crimeTypeFilter = document.getElementById("crimeTypeFilter");
const refreshBtn = document.getElementById("refreshBtn");
const locationInput = document.getElementById("locationInput");
const locationSuggestions = document.getElementById("locationSuggestions");
const latitudeInput = document.getElementById("latitudeInput");
const longitudeInput = document.getElementById("longitudeInput");
const forecastZoneSelect = document.getElementById("forecastZone");
const forecastCrimeTypeSelect = document.getElementById("forecastCrimeType");
const forecastHorizonSelect = document.getElementById("forecastHorizon");
const forecastRefreshBtn = document.getElementById("forecastRefreshBtn");
const forecastStats = document.getElementById("forecastStats");
const forecastSummary = document.getElementById("forecastSummary");

const map = L.map("map").setView([12.9716, 77.5946], 12);
L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 19,
  attribution: "&copy; OpenStreetMap contributors",
}).addTo(map);

const markers = L.layerGroup().addTo(map);
let searchMarker = null;
let resolveTimer = null;
let hourlyChart;
let typeChart;
let forecastIncidentChart;
let forecastHotspotChart;

function safeNum(value) {
  return Number(value || 0);
}

function average(values) {
  if (!values.length) return 0;
  return values.reduce((sum, value) => sum + safeNum(value), 0) / values.length;
}

function setForecastError(message) {
  forecastStats.innerHTML = "";
  forecastZoneTable.innerHTML = "";
  forecastSummary.innerHTML = `<article class="forecast-note"><strong>Forecast load failed</strong><div>${message}</div></article>`;
  if (forecastIncidentChart) {
    forecastIncidentChart.destroy();
    forecastIncidentChart = null;
  }
  if (forecastHotspotChart) {
    forecastHotspotChart.destroy();
    forecastHotspotChart = null;
  }
}

function renderStats(insights) {
  const cards = [
    ["Total Incidents", insights.total_incidents],
    ["Hotspot Cases", insights.hotspot_incidents],
    ["Hotspot Ratio", `${(safeNum(insights.hotspot_ratio) * 100).toFixed(1)}%`],
    ["Model Accuracy", `${(safeNum(insights.training?.accuracy) * 100).toFixed(1)}%`],
    ["ROC-AUC", `${safeNum(insights.training?.roc_auc).toFixed(3)}`],
  ];

  statsCards.innerHTML = cards
    .map(
      ([label, value]) =>
        `<article class="card"><div class="label">${label}</div><div class="value">${value}</div></article>`
    )
    .join("");
}

function renderModelMeta(training) {
  modelMeta.innerHTML = `
    <h3>Model Snapshot</h3>
    <p><strong>Train Rows:</strong> ${training?.rows_train ?? "-"}</p>
    <p><strong>Test Rows:</strong> ${training?.rows_test ?? "-"}</p>
    <p><strong>Positive Rate:</strong> ${((training?.positive_rate ?? 0) * 100).toFixed(1)}%</p>
  `;
}

function renderZoneTable(zones) {
  zoneTable.innerHTML = zones
    .slice(0, 10)
    .map((z) => `<tr><td>${z.zone}</td><td>${z.total}</td><td>${safeNum(z.avg_risk).toFixed(3)}</td></tr>`)
    .join("");
}

function renderIncidentTable(incidents) {
  incidentTable.innerHTML = incidents
    .slice(0, 25)
    .map((r) => `<tr><td>${new Date(r.timestamp).toLocaleString()}</td><td>${r.crime_type}</td><td>${r.zone}</td><td>${safeNum(r.risk_score).toFixed(3)}</td></tr>`)
    .join("");
}

function renderCharts(insights) {
  const hours = insights.hourly_pattern || [];
  const types = insights.top_crime_types || [];

  if (hourlyChart) hourlyChart.destroy();
  if (typeChart) typeChart.destroy();

  hourlyChart = new Chart(document.getElementById("hourlyChart"), {
    type: "line",
    data: {
      labels: hours.map((h) => h.hour),
      datasets: [
        {
          label: "Hotspot Rate",
          data: hours.map((h) => Number(h.hotspot_rate || 0)),
          borderColor: "#1457ff",
          backgroundColor: "rgba(20, 87, 255, 0.16)",
          tension: 0.35,
          fill: true,
        },
      ],
    },
    options: { scales: { y: { min: 0, max: 1 } } },
  });

  typeChart = new Chart(document.getElementById("typeChart"), {
    type: "bar",
    data: {
      labels: types.map((t) => t.crime_type),
      datasets: [
        {
          label: "Incidents",
          data: types.map((t) => t.total),
          backgroundColor: ["#1457ff", "#2d7dff", "#5b9cff", "#58b7ff", "#44b09e", "#39a86d", "#7f8ea7"],
        },
      ],
    },
  });
}

function renderHotspots(hotspots) {
  markers.clearLayers();
  hotspots.forEach((h) => {
    const intensity = Math.min(1, Number(h.hotspot_rate || 0));
    const radius = 5 + intensity * 14;
    const color = intensity > 0.7 ? "#cf2d4f" : intensity > 0.5 ? "#1457ff" : "#0b8f5c";

    L.circleMarker([h.latitude, h.longitude], {
      radius,
      color,
      fillColor: color,
      fillOpacity: 0.3,
      weight: 1,
    })
      .bindPopup(
        `Incidents: ${h.incidents}<br>Avg Risk: ${Number(h.avg_risk).toFixed(3)}<br>Hotspot Rate: ${(Number(h.hotspot_rate) * 100).toFixed(1)}%`
      )
      .addTo(markers);
  });
}

function renderForecastStats(summary, series) {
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
      subtext: "Forecast envelope",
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
        `<article class="card forecast-card"><div class="label">${card.label}</div><div class="value">${card.value}</div><div class="subtext">${card.subtext}</div></article>`
    )
    .join("");
}

function renderForecastSummary(summary, series) {
  const peakDay = summary.peak_forecast_day;
  forecastSummary.innerHTML = `
    <article class="forecast-note">
      <strong>Model Assumption</strong>
      <div>${series.model_notes}</div>
    </article>
    <article class="forecast-note">
      <strong>Peak Forecast Window</strong>
      <div>${peakDay ? `${peakDay.date} with ${peakDay.predicted_incidents} projected incidents and ${(peakDay.predicted_hotspot_rate * 100).toFixed(1)}% hotspot rate.` : "No forecast available."}</div>
    </article>
    <article class="forecast-note">
      <strong>Current Scope</strong>
      <div>Zone: ${series.filters.zone || "All Zones"} | Crime Type: ${series.filters.crime_type || "All Types"} | Horizon: ${series.filters.horizon_days} days</div>
    </article>
  `;
}

function renderForecastZoneTable(rows) {
  forecastZoneTable.innerHTML = rows
    .map(
      (row) =>
        `<tr><td>${row.zone}</td><td>${safeNum(row.projected_incidents).toFixed(1)}</td><td>${(safeNum(row.projected_hotspot_rate) * 100).toFixed(1)}%</td><td>${(safeNum(row.projected_avg_risk) * 100).toFixed(1)}%</td></tr>`
    )
    .join("");
}

function renderForecastCharts(series) {
  const history = series.history || [];
  const forecast = series.forecast || [];
  const historyLabels = history.map((item) => item.date);
  const forecastLabels = forecast.map((item) => item.date);

  if (forecastIncidentChart) forecastIncidentChart.destroy();
  if (forecastHotspotChart) forecastHotspotChart.destroy();

  forecastIncidentChart = new Chart(document.getElementById("forecastIncidentChart"), {
    type: "line",
    data: {
      labels: [...historyLabels, ...forecastLabels],
      datasets: [
        {
          label: "Historical Incidents",
          data: [...history.map((item) => item.incidents), ...forecast.map(() => null)],
          borderColor: "#1457ff",
          backgroundColor: "rgba(20, 87, 255, 0.14)",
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
      plugins: { legend: { display: true } },
    },
  });

  forecastHotspotChart = new Chart(document.getElementById("forecastHotspotChart"), {
    type: "bar",
    data: {
      labels: forecastLabels,
      datasets: [
        {
          label: "Projected Hotspot Rate",
          data: forecast.map((item) => item.predicted_hotspot_rate),
          backgroundColor: forecast.map((item) => (item.predicted_hotspot_rate >= 0.7 ? "#ef6a45" : item.predicted_hotspot_rate >= 0.5 ? "#1457ff" : "#0b8f5c")),
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: { y: { min: 0, max: 1 } },
      plugins: { legend: { display: true } },
    },
  });
}

async function resolveAndPinLocation() {
  const q = (locationInput.value || "").trim();
  if (q.length < 2) return;

  const res = await fetch(`/api/resolve-location?location_name=${encodeURIComponent(q)}`);
  if (!res.ok) return;

  const data = await res.json();
  const lat = Number(data.latitude);
  const lon = Number(data.longitude);

  latitudeInput.value = lat.toFixed(6);
  longitudeInput.value = lon.toFixed(6);

  if (searchMarker) {
    map.removeLayer(searchMarker);
  }

  searchMarker = L.marker([lat, lon]).addTo(map).bindPopup(`Selected: ${data.name}`).openPopup();
  map.setView([lat, lon], 10);
}

async function loadLocationSuggestions(q = "") {
  const res = await fetch(`/api/locations?q=${encodeURIComponent(q)}&limit=10`);
  if (!res.ok) return;
  const names = await res.json();
  locationSuggestions.innerHTML = names.map((n) => `<option value="${n}"></option>`).join("");
}

async function loadForecastOptions() {
  const res = await fetch("/api/forecast/options");
  if (!res.ok) {
    throw new Error(`Forecast options request failed with status ${res.status}`);
  }
  const data = await res.json();
  forecastZoneSelect.innerHTML = `<option value="">All Zones</option>${data.zones.map((item) => `<option value="${item}">${item}</option>`).join("")}`;
  forecastCrimeTypeSelect.innerHTML = `<option value="">All Types</option>${data.crime_types.map((item) => `<option value="${item}">${item}</option>`).join("")}`;
}

async function loadForecastDashboard() {
  const params = new URLSearchParams();
  params.set("horizon_days", forecastHorizonSelect.value);
  if (forecastZoneSelect.value) params.set("zone", forecastZoneSelect.value);
  if (forecastCrimeTypeSelect.value) params.set("crime_type", forecastCrimeTypeSelect.value);

  const res = await fetch(`/api/forecast/overview?${params.toString()}`);
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`Forecast overview request failed with status ${res.status}: ${text}`);
  }

  const payload = await res.json();
  renderForecastStats(payload.summary, payload.series);
  renderForecastSummary(payload.summary, payload.series);
  renderForecastZoneTable(payload.zone_ranking || []);
  renderForecastCharts(payload.series);
}

async function loadDashboard() {
  const topN = Number(topNFilter.value || 80);
  const typeFilter = crimeTypeFilter.value;

  const [insightsRes, hotspotsRes, crimesRes] = await Promise.all([
    fetch("/api/insights"),
    fetch(`/api/hotspots?top_n=${topN}`),
    fetch(typeFilter ? `/api/crimes?crime_type=${encodeURIComponent(typeFilter)}&limit=300` : "/api/crimes?limit=300"),
  ]);

  const insights = await insightsRes.json();
  const hotspots = await hotspotsRes.json();
  const crimes = crimesRes.ok ? await crimesRes.json() : [];

  renderStats(insights);
  renderModelMeta(insights.training || {});
  renderZoneTable(insights.zone_risk || []);
  renderIncidentTable(crimes || []);
  renderCharts(insights);
  renderHotspots(hotspots || []);
}

async function initializeDashboard() {
  try {
    await loadDashboard();
  } catch (err) {
    console.error(err);
    predictResult.textContent = "Failed to load dashboard data.";
    predictResult.style.color = "#cf2d4f";
  }

  try {
    await loadLocationSuggestions();
  } catch (err) {
    console.error(err);
  }

  try {
    await loadForecastOptions();
    await loadForecastDashboard();
  } catch (err) {
    console.error(err);
    setForecastError(err.message || "Check backend status and retry.");
  }
}

predictForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const formData = new FormData(predictForm);
  const payload = Object.fromEntries(formData.entries());

  const latRaw = String(payload.latitude || "").trim();
  const lonRaw = String(payload.longitude || "").trim();
  const locRaw = String(payload.location_name || "").trim();

  if (latRaw) payload.latitude = Number(latRaw);
  else delete payload.latitude;

  if (lonRaw) payload.longitude = Number(lonRaw);
  else delete payload.longitude;

  if (!locRaw) delete payload.location_name;

  ["hour", "day_of_week", "month", "population_density"].forEach((k) => (payload[k] = Number(payload[k])));

  const res = await fetch("/api/predict", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Prediction failed." }));
    predictResult.textContent = err.detail || "Prediction failed. Check input values.";
    predictResult.style.color = "#cf2d4f";
    return;
  }

  const data = await res.json();
  const prob = (Number(data.hotspot_probability) * 100).toFixed(2);
  const where = data.resolved_location ? ` | Location: ${data.resolved_location}` : "";
  predictResult.style.color = data.hotspot_prediction === 1 ? "#1457ff" : "#0b8f5c";
  predictResult.innerHTML = `Hotspot Probability: <strong>${prob}%</strong> | Prediction: <strong>${data.hotspot_prediction}</strong> | Severity: <strong>${data.severity_band}</strong>${where}`;

  if (Number.isFinite(data.resolved_latitude) && Number.isFinite(data.resolved_longitude)) {
    if (searchMarker) map.removeLayer(searchMarker);
    searchMarker = L.marker([data.resolved_latitude, data.resolved_longitude])
      .addTo(map)
      .bindPopup(`Predicted: ${data.resolved_location || "Selected location"}`)
      .openPopup();
    map.setView([data.resolved_latitude, data.resolved_longitude], 10);
  }
});

locationInput.addEventListener("input", async () => {
  await loadLocationSuggestions(locationInput.value);

  if (resolveTimer) clearTimeout(resolveTimer);
  resolveTimer = setTimeout(() => {
    resolveAndPinLocation().catch(() => {});
  }, 500);
});

locationInput.addEventListener("change", () => {
  resolveAndPinLocation().catch(() => {});
});

locationInput.addEventListener("blur", () => {
  resolveAndPinLocation().catch(() => {});
});

refreshBtn.addEventListener("click", () => {
  loadDashboard().catch((err) => {
    console.error(err);
    predictResult.textContent = "Failed to refresh dashboard data.";
    predictResult.style.color = "#cf2d4f";
  });
});

forecastRefreshBtn.addEventListener("click", () => {
  loadForecastDashboard().catch((err) => {
    console.error(err);
    setForecastError(err.message || "Check backend status and retry.");
  });
});

topNFilter.addEventListener("change", () => refreshBtn.click());
crimeTypeFilter.addEventListener("change", () => refreshBtn.click());
forecastZoneSelect.addEventListener("change", () => forecastRefreshBtn.click());
forecastCrimeTypeSelect.addEventListener("change", () => forecastRefreshBtn.click());
forecastHorizonSelect.addEventListener("change", () => forecastRefreshBtn.click());

initializeDashboard();
