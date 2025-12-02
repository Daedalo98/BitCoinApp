// frontend/main.js

const BACKEND_URL = "http://127.0.0.1:8000";

const map = new maplibregl.Map({
  container: "map",
  style: "https://demotiles.maplibre.org/style.json",
  center: [7.6869, 45.0703], // Torino-ish default
  zoom: 12,
});

map.addControl(new maplibregl.NavigationControl(), "top-right");

const searchInput = document.getElementById("search-input");
const btnSearch = document.getElementById("btn-search");
const btnStores = document.getElementById("btn-stores");
const statusEl = document.getElementById("status");

// Keep track of markers so we can clear them
let storeMarkers = [];

// Helpers
function setStatus(msg) {
  statusEl.textContent = msg || "";
}

function clearStoreMarkers() {
  for (const m of storeMarkers) {
    m.remove();
  }
  storeMarkers = [];
}

// Search by text -> /geocode
async function doSearch() {
  const query = searchInput.value.trim();
  if (!query) return;

  setStatus("Cerco posizione...");
  try {
    const url = new URL(BACKEND_URL + "/geocode");
    url.searchParams.set("query", query);
    url.searchParams.set("limit", "5");

    const resp = await fetch(url.toString());
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    const results = await resp.json();

    if (!results.length) {
      setStatus("Nessun risultato.");
      return;
    }

    const first = results[0];
    const lon = first.lon;
    const lat = first.lat;

    map.flyTo({ center: [lon, lat], zoom: 14 });
    setStatus(first.display_name);
  } catch (err) {
    console.error(err);
    setStatus("Errore nella geocodifica.");
  }
}

// Fetch stores near center -> /stores
async function doFetchStores() {
  const center = map.getCenter(); // {lng, lat}
  const lat = center.lat;
  const lon = center.lng;
  const radius = 5000; // meters, as in README example

  setStatus("Cerco negozi Bitcoin...");
  clearStoreMarkers();

  try {
    const url = new URL(BACKEND_URL + "/stores");
    url.searchParams.set("lat", lat.toString());
    url.searchParams.set("lon", lon.toString());
    url.searchParams.set("radius_m", radius.toString());

    const resp = await fetch(url.toString());
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    const data = await resp.json();

    const stores = data.stores || [];
    if (!stores.length) {
      setStatus("Nessun negozio trovato in questa zona.");
      return;
    }

    for (const s of stores) {
      const markerEl = document.createElement("div");
      markerEl.className = "store-marker";
      markerEl.style.width = "10px";
      markerEl.style.height = "10px";
      markerEl.style.borderRadius = "50%";
      markerEl.style.background = "#f90";

      const marker = new maplibregl.Marker(markerEl)
        .setLngLat([s.lon, s.lat])
        .setPopup(
          new maplibregl.Popup({ offset: 25 }).setHTML(`
            <strong>${s.name || "Senza nome"}</strong><br/>
            ID: ${s.id}<br/>
            Distanza: ${s.distance_m.toFixed(0)} m
          `)
        )
        .addTo(map);

      storeMarkers.push(marker);
    }

    setStatus(`Trovati ${stores.length} negozi Bitcoin.`);
  } catch (err) {
    console.error(err);
    setStatus("Errore nel recupero dei negozi.");
  }
}

// Wire events
btnSearch.addEventListener("click", doSearch);
btnStores.addEventListener("click", doFetchStores);
searchInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter") doSearch();
});
