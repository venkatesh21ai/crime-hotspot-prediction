const state = {
  districts: [],
  selectedDistrict: 'Chennai',
  selectedYear: '',
  selectedMonthValue: '',
  seriesData: [],
  map: null,
  markerLayer: null,
  activeMarker: null,
  trendChart: null,
  crimeMixChart: null,
};

const overviewCards = document.getElementById('overviewCards');
const districtSearch = document.getElementById('districtSearch');
const districtSelect = document.getElementById('districtSelect');
const yearSelect = document.getElementById('yearSelect');
const monthSelect = document.getElementById('monthSelect');
const loadDistrictButton = document.getElementById('loadDistrictButton');
const liveMetrics = document.getElementById('liveMetrics');
const snapshotNarrative = document.getElementById('snapshotNarrative');
const modelTableBody = document.getElementById('modelTableBody');
const forecastList = document.getElementById('forecastList');
const monitorSubtitle = document.getElementById('monitorSubtitle');
const officialCsvFile = document.getElementById('officialCsvFile');
const uploadOfficialButton = document.getElementById('uploadOfficialButton');
const uploadStatus = document.getElementById('uploadStatus');
const exactMonthMetrics = document.getElementById('exactMonthMetrics');
const exactMonthTableBody = document.getElementById('exactMonthTableBody');
const MONTH_LABELS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

function badgeClass(riskBand) {
  const key = (riskBand || '').toLowerCase();
  if (key === 'critical') return 'badge-critical';
  if (key === 'high') return 'badge-high';
  if (key === 'moderate') return 'badge-moderate';
  return 'badge-low';
}

async function fetchJson(url) {
  const response = await fetch(url);
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  return response.json();
}

function renderOverview(data) {
  const items = [
    ['Districts Covered', data.district_count, 'Tamil Nadu districts in the monitoring lab'],
    ['Months Covered', data.months_covered, 'Historical plus current monthly window'],
    ['Latest Month', data.latest_month, 'Latest month available in the extension'],
    ['Current Incidents', data.current_incidents, 'Statewide total for the latest month'],
  ];
  overviewCards.innerHTML = items.map(([label, value, note]) => `
    <article class="metric-card">
      <p>${label}</p>
      <h3>${value}</h3>
      <p>${note}</p>
    </article>
  `).join('');
}

function renderDistrictSelect(items) {
  districtSelect.innerHTML = items.map((item) => `<option value="${item.district}">${item.district}</option>`).join('');
  districtSelect.value = state.selectedDistrict;
}

function extractMonthParts(monthLabel) {
  const [monthName, yearText] = monthLabel.split(' ');
  return {
    monthName,
    year: Number(yearText),
    monthNumber: MONTH_LABELS.indexOf(monthName) + 1,
  };
}

function renderYearSelect(series) {
  const years = [...new Set(series.map((item) => extractMonthParts(item.month_label).year))].sort((a, b) => a - b);
  if (!state.selectedYear || !years.includes(Number(state.selectedYear))) {
    state.selectedYear = String(years[years.length - 1] || '');
  }
  yearSelect.innerHTML = years.map((year) => `<option value="${year}">${year}</option>`).join('');
  yearSelect.value = state.selectedYear;
}

function renderMonthSelect(series) {
  renderYearSelect(series);
  const selectedYearNumber = Number(state.selectedYear);
  const availableMonths = new Map();

  series.forEach((item) => {
    const parts = extractMonthParts(item.month_label);
    if (parts.year === selectedYearNumber) {
      availableMonths.set(parts.monthNumber, item.month_label);
    }
  });

  monthSelect.innerHTML = MONTH_LABELS.map((label, index) => {
    const monthNumber = index + 1;
    const monthValue = availableMonths.get(monthNumber) || `${label} ${selectedYearNumber}`;
    const disabled = availableMonths.has(monthNumber) ? '' : ' disabled';
    const suffix = availableMonths.has(monthNumber) ? '' : ' (No data)';
    return `<option value="${monthValue}"${disabled}>${label}${suffix}</option>`;
  }).join('');

  const availableValues = [...availableMonths.values()];
  if (!state.selectedMonthValue || !availableValues.includes(state.selectedMonthValue)) {
    state.selectedMonthValue = availableValues[availableValues.length - 1] || '';
  }
  if (state.selectedMonthValue) {
    monthSelect.value = state.selectedMonthValue;
  }
}

function renderLiveMonitor(snapshot, outlook) {
  const riskBadge = `<span class="${badgeClass(outlook.risk_band)}">${outlook.risk_band}</span>`;
  liveMetrics.innerHTML = `
    <div class="live-pill"><span>District</span><strong>${snapshot.district}</strong></div>
    <div class="live-pill"><span>Latest Month</span><strong>${snapshot.month_label}</strong></div>
    <div class="live-pill"><span>Incident Count</span><strong>${snapshot.incident_count}</strong></div>
    <div class="live-pill"><span>Projected Next Month</span><strong>${outlook.projected_next_month_incidents}</strong></div>
    <div class="live-pill"><span>Risk Probability</span><strong>${(outlook.risk_probability * 100).toFixed(1)}%</strong></div>
    <div class="live-pill"><span>Risk Band</span><strong>${riskBadge}</strong></div>
    <div class="live-pill"><span>Best Model</span><strong>${outlook.best_model}</strong></div>
    <div class="live-pill"><span>Live Refresh</span><strong>${outlook.refresh_timestamp}</strong></div>
  `;
  snapshotNarrative.innerHTML = `
    <p><strong>Monthly Summary.</strong> ${snapshot.description}</p>
    <p><strong>Operational Outlook.</strong> Next-month confidence is ${(outlook.confidence * 100).toFixed(1)}% and anomaly score is ${outlook.anomaly_score}.</p>
  `;
  monitorSubtitle.textContent = `${snapshot.district} district live monitor based on the latest monthly operational data.`;
}

function destroyChart(chart) {
  if (chart) chart.destroy();
}

function renderTrendChart(series) {
  const ctx = document.getElementById('trendChart');
  destroyChart(state.trendChart);
  state.trendChart = new Chart(ctx, {
    type: 'line',
    data: {
      labels: series.map((item) => item.month_label),
      datasets: [
        {
          label: 'Incident Count',
          data: series.map((item) => item.incident_count),
          borderColor: '#2f6df6',
          backgroundColor: 'rgba(47,109,246,0.14)',
          tension: 0.28,
          fill: true,
        },
      ],
    },
    options: {
      maintainAspectRatio: false,
      plugins: { legend: { display: true } },
      scales: { x: { ticks: { maxRotation: 90, minRotation: 60 } } },
    },
  });
}

function renderCrimeMixChart(detail) {
  const ctx = document.getElementById('crimeMixChart');
  destroyChart(state.crimeMixChart);
  state.crimeMixChart = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: ['Murder', 'Attempt to Murder', 'Women Safety', 'Sexual Offence', 'Cyber Crime', 'Property Crime', 'Economic Offence'],
      datasets: [
        {
          label: `${detail.month_label} Crime Mix`,
          data: [
            detail.murder_cases,
            detail.attempt_to_murder_cases,
            detail.women_safety_cases,
            detail.sexual_offence_cases,
            detail.cyber_crime_cases,
            detail.property_crime_cases,
            detail.economic_offence_cases,
          ],
          backgroundColor: ['#2f6df6', '#4b88ff', '#669cff', '#8ab1ff', '#aac5ff', '#c8d8ff', '#dbe6ff'],
          borderRadius: 10,
        },
      ],
    },
    options: {
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: { y: { beginAtZero: true } },
    },
  });
}

function renderModelTable(payload) {
  modelTableBody.innerHTML = payload.classification_models.map((item) => `
    <tr>
      <td>${item.model}</td>
      <td>${item.accuracy}</td>
      <td>${item.precision}</td>
      <td>${item.recall}</td>
      <td>${item.f1_score}</td>
      <td>${item.roc_auc}</td>
    </tr>
  `).join('');
}

function renderForecast(items) {
  forecastList.innerHTML = items.map((item) => `
    <article class="forecast-item">
      <h4>${item.month_label}</h4>
      <p>Projected incidents: <strong>${item.projected_incidents}</strong></p>
      <p>Projected risk level: <strong>${(item.projected_risk * 100).toFixed(1)}%</strong></p>
    </article>
  `).join('');
}

function renderSourceMetadata(metadata) {
  uploadStatus.innerHTML = `
    <strong>Current Source:</strong> ${metadata.source_mode}<br>
    <strong>File:</strong> ${metadata.file_name}<br>
    <strong>Rows:</strong> ${metadata.uploaded_rows} |
    <strong>Districts:</strong> ${metadata.district_count} |
    <strong>Year Range:</strong> ${metadata.min_year} - ${metadata.max_year}<br>
    <strong>Latest Month:</strong> ${metadata.latest_month}
  `;
}

function renderExactMonthMetrics(rows) {
  if (!rows.length) {
    exactMonthMetrics.innerHTML = '<div class="exact-month-pill"><span>Status</span><strong>No month data</strong></div>';
    return;
  }
  const totalIncidents = rows.reduce((sum, item) => sum + Number(item.incident_count || 0), 0);
  const totalMurder = rows.reduce((sum, item) => sum + Number(item.murder_cases || 0), 0);
  const totalWomenSafety = rows.reduce((sum, item) => sum + Number(item.women_safety_cases || 0), 0);
  const sourceMode = rows[0].source_type || 'generated_lab';
  exactMonthMetrics.innerHTML = `
    <div class="exact-month-pill"><span>Rows Loaded</span><strong>${rows.length}</strong></div>
    <div class="exact-month-pill"><span>Total Incidents</span><strong>${totalIncidents}</strong></div>
    <div class="exact-month-pill"><span>Murder Cases</span><strong>${totalMurder}</strong></div>
    <div class="exact-month-pill"><span>Women Safety Cases</span><strong>${totalWomenSafety}</strong></div>
    <div class="exact-month-pill"><span>Source Mode</span><strong>${sourceMode}</strong></div>
    <div class="exact-month-pill"><span>Month</span><strong>${rows[0].month_label}</strong></div>
  `;
}

function renderExactMonthTable(rows) {
  if (!rows.length) {
    exactMonthTableBody.innerHTML = `
      <tr>
        <td colspan="11">No exact month rows are available for the selected district/year/month.</td>
      </tr>
    `;
    return;
  }
  exactMonthTableBody.innerHTML = rows.map((item) => `
    <tr>
      <td>${item.district}</td>
      <td>${item.month_label}</td>
      <td>${item.incident_count}</td>
      <td>${item.murder_cases}</td>
      <td>${item.women_safety_cases}</td>
      <td>${item.sexual_offence_cases}</td>
      <td>${item.cyber_crime_cases}</td>
      <td>${item.property_crime_cases}</td>
      <td>${item.arrests_made}</td>
      <td>${(Number(item.charge_sheet_rate || 0) * 100).toFixed(1)}%</td>
      <td>${item.source_type}</td>
    </tr>
  `).join('');
}

function syncMapSelection(district) {
  if (!state.markerLayer) return;
  state.markerLayer.eachLayer((layer) => {
    const isActive = layer.options.title === district;
    layer.setStyle({ color: isActive ? '#d24b54' : '#2f6df6', fillColor: isActive ? '#d24b54' : '#2f6df6' });
    if (isActive) {
      state.map.setView(layer.getLatLng(), 7);
      state.activeMarker = layer;
    }
  });
}

async function loadDistrictView(district) {
  state.selectedDistrict = district;
  districtSelect.value = district;
  districtSearch.value = district;

  const [series, livePayload] = await Promise.all([
    fetchJson(`/api/research/series?district=${encodeURIComponent(district)}`),
    fetchJson(`/api/research/live-monitor?district=${encodeURIComponent(district)}`),
  ]);

  state.seriesData = series;
  renderMonthSelect(series);
  renderLiveMonitor(livePayload.snapshot, livePayload.outlook);
  renderTrendChart(series);
  renderForecast(livePayload.forecast);
  syncMapSelection(district);
  await loadMonthDetail();
}

async function loadMonthDetail() {
  const district = districtSelect.value;
  if (!monthSelect.value) {
    return;
  }
  const [monthName, yearText] = monthSelect.value.split(' ');
  const monthLookup = {
    Jan: 1, Feb: 2, Mar: 3, Apr: 4, May: 5, Jun: 6,
    Jul: 7, Aug: 8, Sep: 9, Oct: 10, Nov: 11, Dec: 12,
  };
  const detail = await fetchJson(`/api/research/month-detail?district=${encodeURIComponent(district)}&year=${yearText}&month=${monthLookup[monthName]}`);
  renderCrimeMixChart(detail);
  const exactRows = await fetchJson(`/api/research/exact-month?district=${encodeURIComponent(district)}&year=${yearText}&month=${monthLookup[monthName]}`);
  renderExactMonthMetrics(exactRows);
  renderExactMonthTable(exactRows);
}

async function resolveSearchAndLoad() {
  const query = districtSearch.value.trim();
  if (!query) return;
  const resolved = await fetchJson(`/api/research/resolve?q=${encodeURIComponent(query)}`);
  if (!resolved.district) return;
  await loadDistrictView(resolved.district);
}

async function initializeMap() {
  const points = await fetchJson('/api/research/map-points');
  state.map = L.map('researchMap').setView([11.1, 78.4], 6.5);
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 18,
    attribution: '&copy; OpenStreetMap contributors',
  }).addTo(state.map);

  state.markerLayer = L.layerGroup().addTo(state.map);
  points.forEach((point) => {
    const marker = L.circleMarker([point.lat, point.lon], {
      radius: 8,
      color: '#2f6df6',
      fillColor: '#2f6df6',
      fillOpacity: 0.75,
      weight: 2,
      title: point.district,
    });
    marker.bindPopup(`<strong>${point.district}</strong><br>${point.month_label}<br>Incidents: ${point.incident_count}`);
    marker.on('click', async () => {
      await loadDistrictView(point.district);
    });
    state.markerLayer.addLayer(marker);
  });
};

async function initializePage() {
  const [overview, districts, models, metadata] = await Promise.all([
    fetchJson('/api/research/overview'),
    fetchJson('/api/research/districts'),
    fetchJson('/api/research/models'),
    fetchJson('/api/research/source-metadata'),
  ]);
  state.districts = districts;
  renderOverview(overview);
  renderDistrictSelect(districts);
  renderModelTable(models);
  renderSourceMetadata(metadata);
  await initializeMap();
  await loadDistrictView(state.selectedDistrict);
}

loadDistrictButton.addEventListener('click', resolveSearchAndLoad);
districtSelect.addEventListener('change', async (event) => loadDistrictView(event.target.value));
yearSelect.addEventListener('change', async (event) => {
  state.selectedYear = event.target.value;
  renderMonthSelect(state.seriesData);
  await loadMonthDetail();
});
monthSelect.addEventListener('change', async (event) => {
  state.selectedMonthValue = event.target.value;
  await loadMonthDetail();
});
districtSearch.addEventListener('keydown', async (event) => {
  if (event.key === 'Enter') {
    event.preventDefault();
    await resolveSearchAndLoad();
  }
});
uploadOfficialButton.addEventListener('click', async () => {
  const file = officialCsvFile.files?.[0];
  if (!file) {
    uploadStatus.textContent = 'Choose a CSV file before uploading.';
    return;
  }
  const formData = new FormData();
  formData.append('file', file);
  uploadStatus.textContent = 'Uploading official monthly file...';
  const response = await fetch('/api/research/upload-official-csv', {
    method: 'POST',
    body: formData,
  });
  const payload = await response.json();
  if (!response.ok) {
    uploadStatus.textContent = payload.detail || 'Upload failed.';
    return;
  }
  renderSourceMetadata(payload);
  await loadDistrictView(districtSelect.value);
});

initializePage().catch((error) => {
  console.error(error);
  snapshotNarrative.innerHTML = '<p>The research extension could not load. Restart the extension server and refresh the page.</p>';
});
