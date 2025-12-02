// URL del backend FastAPI
const BACKEND_BASE_URL = "http://127.0.0.1:8000";

const statusEl = document.getElementById("status");
const searchInput = document.getElementById("search-input");
const searchBtn = document.getElementById("search-btn");
const findStoresBtn = document.getElementById("find-stores-btn");

// Crea la mappa MapLibre
// Centro iniziale: Torino
const map = new maplibregl.Map({
  container: "map",
  style: "https://demotiles.maplibre.org/style.json", // stile libero basato su OSM
  center: [7.6869, 45.0703], // [lon, lat]
  zoom: 12
});

// Aggiungi controlli di zoom/rotazione
map.addControl(new maplibregl.NavigationControl(), "top-right");

// Manteniamo la lista dei marker per poterli cancellare quando facciamo una nuova ricerca
let storeMarkers = [];

/**
 * Imposta un messaggio di stato (sopra la mappa)
 */
function setStatus(message) {
  statusEl.textContent = message || "";
}

/**
 * Pulisce i marker dei negozi dalla mappa
 */
function clearStoreMarkers() {
  for (const m of storeMarkers) {
    m.remove();
  }
  storeMarkers = [];
}

/**
 * Chiama il backend /geocode e centra la mappa
 */
async function searchLocation() {
  const q = searchInput.value.trim();
  if (!q) {
    setStatus("Inserisci un luogo da cercare.");
    return;
  }

  try {
    setStatus("Cerco posizione...");
    const url = `${BACKEND_BASE_URL}/geocode?query=${encodeURIComponent(q)}`;
    const resp = await fetch(url);
    if (!resp.ok) {
      throw new Error(`Geocode error: HTTP ${resp.status}`);
    }
    const results = await resp.json();

    if (!results.length) {
      setStatus("Nessun risultato trovato.");
      return;
    }

    const first = results[0];
    const lat = first.lat;
    const lon = first.lon;

    map.flyTo({ center: [lon, lat], zoom: 13 });
    setStatus(`Trovato: ${first.display_name}`);
  } catch (err) {
    console.error(err);
    setStatus("Errore durante la geocodifica.");
  }
}

/**
 * Chiama il backend /stores usando il centro della mappa
 */
async function findStoresNearCenter() {
  const center = map.getCenter();
  const lon = center.lng;
  const lat = center.lat;
  const radiusM = 5000; // raggio in metri

  try {
    setStatus("Cerco negozi Bitcoin...");
    const url = `${BACKEND_BASE_URL}/stores?lat=${lat}&lon=${lon}&radius_m=${radiusM}`;
    const resp = await fetch(url);
    if (!resp.ok) {
      throw new Error(`Stores error: HTTP ${resp.status}`);
    }

    const data = await resp.json();
    const stores = data.stores || [];

    clearStoreMarkers();

    if (!stores.length) {
      setStatus("Nessun negozio trovato in zona.");
      return;
    }

    // Aggiungi marker per ogni negozio
    for (const s of stores) {
      const marker = new maplibregl.Marker()
        .setLngLat([s.lon, s.lat])
        .setPopup(
          new maplibregl.Popup({ offset: 25 }).setHTML(`
            <strong>${s.name || "Senza nome"}</strong><br/>
            ID: ${s.id}<br/>
            Distanza: ${s.distance_m ? s.distance_m.toFixed(0) + " m" : "N/A"}
          `)
        )
        .addTo(map);

      storeMarkers.push(marker);
    }

    setStatus(`Trovati ${stores.length} negozi Bitcoin.`);
  } catch (err) {
    console.error(err);
    setStatus("Errore durante la ricerca dei negozi.");
  }
}

// Event handlers
searchBtn.addEventListener("click", searchLocation);
searchInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter") {
    searchLocation();
  }
});

findStoresBtn.addEventListener("click", findStoresNearCenter);
