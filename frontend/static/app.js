const searchInput = document.getElementById("searchInput");
const areaSuggestions = document.getElementById("areaSuggestions");
const searchBtn = document.getElementById("searchBtn");
const resultCountBadge = document.getElementById("resultCountBadge");
const featuredCard = document.getElementById("featuredCard");
const crimeList = document.getElementById("crimeList");

const map = L.map("map").setView([11.1271, 78.6569], 7);
L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 18,
  attribution: "&copy; OpenStreetMap contributors",
}).addTo(map);

const markerLayer = L.layerGroup().addTo(map);
let selectedMarker = null;
let mapPoints = [];

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function renderFeatured(record) {
  if (!record) {
    featuredCard.innerHTML = `
      <div class="empty-box">
        Type a Tamil Nadu location. The first district-specific crime result will appear here.
      </div>
    `;
    return;
  }

  featuredCard.innerHTML = `
    <h2 class="featured-title">${escapeHtml(record.crime_type)}</h2>
    <div class="featured-sub">${escapeHtml(record.area_name)}, ${escapeHtml(record.district)}, Tamil Nadu</div>

    <div class="feature-grid">
      <article class="feature-box">
        <div class="feature-label">Location</div>
        <div class="feature-value">${escapeHtml(record.area_name)}</div>
      </article>
      <article class="feature-box">
        <div class="feature-label">District</div>
        <div class="feature-value">${escapeHtml(record.district)}</div>
      </article>
      <article class="feature-box">
        <div class="feature-label">Date</div>
        <div class="feature-value">${escapeHtml(record.incident_date)}</div>
      </article>
      <article class="feature-box">
        <div class="feature-label">Time</div>
        <div class="feature-value">${escapeHtml(record.incident_time || "Unknown")}</div>
      </article>
    </div>

    <section class="feature-section">
      <h3>Description</h3>
      <p>${escapeHtml(record.short_description)}</p>
    </section>

    <section class="feature-section">
      <h3>Case Issue</h3>
      <p>${escapeHtml(record.case_issue)}</p>
    </section>
  `;
}

function renderCrimeList(records) {
  resultCountBadge.textContent = `${records.length} records`;

  if (!records.length) {
    crimeList.innerHTML = '<div class="empty-box">No district-specific records were found for this search.</div>';
    return;
  }

  crimeList.innerHTML = records.map((record, index) => `
    <article class="crime-item">
      <div class="crime-top">
        <div>
          <h3>${index + 1}. ${escapeHtml(record.crime_type)}</h3>
          <div class="crime-desc">${escapeHtml(record.area_name)}, ${escapeHtml(record.district)}</div>
        </div>
        <div class="crime-chip">${escapeHtml(record.incident_date)}</div>
      </div>
      <div class="crime-meta">
        <article class="crime-meta-box">
          <div class="crime-label">Location</div>
          <div class="crime-value">${escapeHtml(record.area_name)}</div>
        </article>
        <article class="crime-meta-box">
          <div class="crime-label">District</div>
          <div class="crime-value">${escapeHtml(record.district)}</div>
        </article>
        <article class="crime-meta-box">
          <div class="crime-label">Date</div>
          <div class="crime-value">${escapeHtml(record.incident_date)}</div>
        </article>
        <article class="crime-meta-box">
          <div class="crime-label">Time</div>
          <div class="crime-value">${escapeHtml(record.incident_time || "Unknown")}</div>
        </article>
      </div>
      <div class="feature-section">
        <h3>Description</h3>
        <p>${escapeHtml(record.short_description)}</p>
      </div>
    </article>
  `).join("");
}

function updateSelectedMarker(resolved) {
  if (!resolved || !Number.isFinite(resolved.latitude) || !Number.isFinite(resolved.longitude)) return;
  if (selectedMarker) {
    map.removeLayer(selectedMarker);
  }
  selectedMarker = L.marker([resolved.latitude, resolved.longitude]).addTo(map);
  selectedMarker.bindPopup(`${resolved.label}`).openPopup();
  map.setView([resolved.latitude, resolved.longitude], 10);
}

async function loadSuggestions(q = "") {
  const res = await fetch(`/api/areas?q=${encodeURIComponent(q)}&limit=10`);
  if (!res.ok) return;
  const items = await res.json();
  areaSuggestions.innerHTML = items.map((item) => `<option value="${escapeHtml(item)}"></option>`).join("");
}

async function loadMapPoints() {
  const res = await fetch("/api/map-points");
  if (!res.ok) return;
  mapPoints = await res.json();
  markerLayer.clearLayers();
  mapPoints.forEach((point) => {
    L.circleMarker([point.latitude, point.longitude], {
      radius: 6,
      color: "#1457ff",
      fillColor: "#1457ff",
      fillOpacity: 0.4,
      weight: 1,
    })
      .bindPopup(`${point.label}, ${point.district}`)
      .on("click", () => {
        searchInput.value = point.label;
        searchByLocation(point.label);
      })
      .addTo(markerLayer);
  });
}

function nearestPoint(lat, lng) {
  if (!mapPoints.length) return null;
  let best = null;
  let bestDistance = Infinity;
  mapPoints.forEach((point) => {
    const distance = Math.hypot(point.latitude - lat, point.longitude - lng);
    if (distance < bestDistance) {
      bestDistance = distance;
      best = point;
    }
  });
  return best;
}

async function searchByLocation(query) {
  const cleanQuery = (query || "").trim();
  const params = new URLSearchParams();
  if (cleanQuery) params.set("q", cleanQuery);
  params.set("limit", "20");

  const [featuredRes, recordsRes, resolveRes] = await Promise.all([
    fetch(`/api/featured?${params.toString()}`),
    fetch(`/api/records?${params.toString()}`),
    cleanQuery ? fetch(`/api/resolve-location?q=${encodeURIComponent(cleanQuery)}`) : Promise.resolve({ ok: false }),
  ]);

  const featuredPayload = featuredRes.ok ? await featuredRes.json() : { record: null };
  const records = recordsRes.ok ? await recordsRes.json() : [];
  renderFeatured(featuredPayload.record || null);
  renderCrimeList(records || []);

  if (resolveRes.ok) {
    const resolved = await resolveRes.json();
    if (resolved && resolved.label) {
      updateSelectedMarker(resolved);
    }
  }
}

searchBtn.addEventListener("click", () => {
  searchByLocation(searchInput.value).catch(console.error);
});

searchInput.addEventListener("input", () => {
  loadSuggestions(searchInput.value).catch(() => {});
});

searchInput.addEventListener("change", () => {
  searchByLocation(searchInput.value).catch(console.error);
});

map.on("click", (event) => {
  const point = nearestPoint(event.latlng.lat, event.latlng.lng);
  if (!point) return;
  searchInput.value = point.label;
  searchByLocation(point.label).catch(console.error);
});

async function initializeApp() {
  await Promise.all([loadSuggestions(), loadMapPoints()]);
  renderFeatured(null);
  renderCrimeList([]);
}

initializeApp().catch(console.error);
