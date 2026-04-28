const state = {
  map: null,
  markerLayer: null,
  markersById: new Map(),
  currentQuery: 'Chennai',
};

const locationSearch = document.getElementById('locationSearch');
const searchButton = document.getElementById('searchButton');
const summaryGrid = document.getElementById('summaryGrid');
const highlightCard = document.getElementById('highlightCard');
const incidentTableBody = document.getElementById('incidentTableBody');
const summarySubtitle = document.getElementById('summarySubtitle');

async function fetchJson(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`Request failed: ${response.status}`);
  return response.json();
}

function renderSummary(overview) {
  if (!overview.district) {
    summaryGrid.innerHTML = '';
    highlightCard.innerHTML = '<p>No matching crime location records were found for this search.</p>';
    return;
  }
  summaryGrid.innerHTML = `
    <div class="summary-pill"><span>District</span><strong>${overview.district}</strong></div>
    <div class="summary-pill"><span>Incidents Listed</span><strong>${overview.incident_count}</strong></div>
    <div class="summary-pill"><span>Areas Covered</span><strong>${overview.areas_covered}</strong></div>
    <div class="summary-pill"><span>Top Crime Type</span><strong>${overview.top_crime_type}</strong></div>
  `;
}

function renderHighlight(record) {
  if (!record) {
    highlightCard.innerHTML = '<p>No incident selected yet.</p>';
    return;
  }
  highlightCard.innerHTML = `
    <p><strong>Exact Area.</strong> ${record.area_name}, ${record.district}</p>
    <p><strong>Crime Type.</strong> ${record.crime_type}</p>
    <p><strong>Date and Time.</strong> ${record.incident_date} at ${record.incident_time}</p>
    <p><strong>Description.</strong> ${record.description}</p>
    <p><strong>Coordinates.</strong> ${record.latitude}, ${record.longitude}</p>
  `;
}

function renderIncidents(records) {
  incidentTableBody.innerHTML = records.map((record) => `
    <tr data-record-id="${record.record_id}">
      <td>${record.crime_type}</td>
      <td>${record.area_name}</td>
      <td>${record.district}</td>
      <td>${record.incident_date}</td>
      <td>${record.incident_time}</td>
      <td>${record.description}</td>
    </tr>
  `).join('');
}

function focusMarker(record) {
  const marker = state.markersById.get(record.record_id);
  if (!marker) return;
  state.map.setView(marker.getLatLng(), 11);
  marker.openPopup();
}

async function loadSearch(query) {
  state.currentQuery = query;
  locationSearch.value = query;
  const [overview, incidents, resolved] = await Promise.all([
    fetchJson(`/api/locator/district-overview?q=${encodeURIComponent(query)}`),
    fetchJson(`/api/locator/incidents?q=${encodeURIComponent(query)}&limit=25`),
    fetchJson(`/api/locator/resolve?q=${encodeURIComponent(query)}`),
  ]);

  summarySubtitle.textContent = resolved.district
    ? `Showing exact area-level incidents for ${resolved.area_name}, ${resolved.district}.`
    : 'Search a district, village, or area to load incident details.';

  renderSummary(overview);
  renderIncidents(incidents);
  renderHighlight(incidents[0]);
  if (incidents[0]) {
    focusMarker(incidents[0]);
  } else if (resolved.lat && resolved.lon) {
    state.map.setView([resolved.lat, resolved.lon], 10);
  }
}

async function initializeMap() {
  const points = await fetchJson('/api/locator/map-points');
  state.map = L.map('exactMap').setView([11.1, 78.4], 7);
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 18,
    attribution: '&copy; OpenStreetMap contributors',
  }).addTo(state.map);

  state.markerLayer = L.layerGroup().addTo(state.map);
  points.forEach((point) => {
    const marker = L.circleMarker([point.lat, point.lon], {
      radius: 6,
      color: '#d24b54',
      fillColor: '#d24b54',
      fillOpacity: 0.72,
      weight: 2,
    });
    marker.bindPopup(`<strong>${point.area_name}</strong><br>${point.district}<br>${point.crime_type}<br>${point.incident_date}`);
    marker.on('click', async () => {
      await loadSearch(point.area_name);
    });
    state.markerLayer.addLayer(marker);
    state.markersById.set(point.record_id, marker);
  });
}

searchButton.addEventListener('click', async () => {
  const query = locationSearch.value.trim();
  if (!query) return;
  await loadSearch(query);
});

locationSearch.addEventListener('keydown', async (event) => {
  if (event.key === 'Enter') {
    event.preventDefault();
    const query = locationSearch.value.trim();
    if (!query) return;
    await loadSearch(query);
  }
});

initializeMap()
  .then(() => loadSearch(state.currentQuery))
  .catch((error) => {
    console.error(error);
    highlightCard.innerHTML = '<p>The exact location explorer could not load. Restart the locator server and refresh the page.</p>';
  });
