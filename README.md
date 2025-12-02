# Bitcoin Open Map Backend & Frontend

A small **self-hostable** web app that shows a map of places that accept **Bitcoin**, using only **open-source** tools:

- **Backend**: [FastAPI](https://fastapi.tiangolo.com/)  
- **Data sources**:
  - [OpenStreetMap Overpass API](https://overpass-api.de/) – to find places with `payment:bitcoin=yes`
  - [Nominatim](https://nominatim.openstreetmap.org/) – to geocode addresses
- **Frontend**: Static HTML + JS using [MapLibre GL JS](https://maplibre.org/projects/maplibre-gl-js/)

No API keys, no proprietary services.

---

## 🔧 Features

- `GET /geocode` → converts address text (e.g. `"Torino, Italy"`) into latitude/longitude using Nominatim  
- `GET /stores` → finds OSM elements (nodes/ways/relations) with `payment:bitcoin=yes` around a given point using Overpass  
- Simple frontend:
  - Search for a location
  - Center the map there
  - Fetch and display Bitcoin-accepting locations as markers

---

## 📁 Project structure

```text
bitcoin_map_backend/
├─ app/
│  ├─ __init__.py
│  ├─ main.py              # FastAPI app entry point
│  ├─ config.py            # Settings (Nominatim, Overpass URLs, app info)
│  ├─ models.py            # Pydantic models
│  ├─ services/
│  │   ├─ geocode.py       # Nominatim integration
│  │   └─ stores.py        # Overpass integration
├─ frontend/
│  ├─ index.html           # MapLibre UI
│  ├─ main.js              # Frontend logic (calls FastAPI)
│  └─ style.css            # Basic styling
├─ tests/                  # (placeholder for tests)
├─ .env                    # Local environment overrides (ignored by git)
├─ .gitignore
├─ requirements.txt
└─ README.md
````

---

## 🧩 Requirements

You need:

* Python **3.10+** (3.11/3.12 are fine)
* Git
* (Optional but recommended) [virtualenv / venv](https://docs.python.org/3/library/venv.html)

On Ubuntu/Debian you can install basics with:

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git
```

---

## 🚀 Getting started

Below are step-by-step instructions to clone and run the project.

### 1. Clone the repository

```bash
git clone https://github.com/USERNAME/bitcoin_map_backend.git
cd bitcoin_map_backend
```

> Replace `USERNAME` with your GitHub username if needed.

---

### 2. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

On Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

---

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

### 4. Configure environment (optional)

The project uses a `.env` file (ignored by git) to override default settings.
By default, it uses public OSM endpoints:

* `https://nominatim.openstreetmap.org/search`
* `https://overpass-api.de/api/interpreter`

You can override them by creating/editing `.env`:

```env
NOMINATIM_URL=https://your-self-hosted-nominatim/search
OVERPASS_URL=https://your-self-hosted-overpass/api/interpreter
```

If you don’t create `.env`, the defaults in `app/config.py` will be used.

---

### 5. Run the FastAPI backend

From the project root:

```bash
source .venv/bin/activate  # if not already active
uvicorn app.main:app --reload
```

You should see something like:

```text
Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

#### Backend useful URLs

* Health check: [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)
* Interactive API docs (Swagger UI): [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
* Alternative docs (ReDoc): [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

---

### 6. Run the frontend (static files)

Open a **second terminal** and go to the `frontend` folder:

```bash
cd path/to/bitcoin_map_backend/frontend
python3 -m http.server 5500
```

This serves the frontend at:

> [http://127.0.0.1:5500/](http://127.0.0.1:5500/)

Make sure the backend (FastAPI) is still running on `http://127.0.0.1:8000`.

---

## 🗺️ Using the app

1. Open the frontend in your browser:
   [http://127.0.0.1:5500/](http://127.0.0.1:5500/)

2. You’ll see:

   * A map (MapLibre, using OSM tiles)
   * A small control panel on the top-left with:

     * a **search input**
     * a **“Cerca”** button
     * a **“Trova negozi Bitcoin vicino al centro”** button
     * a status message

3. Example flow:

   * Type: `Torino, Italia` and click **Cerca**

     * The frontend calls `GET /geocode` on FastAPI
     * The map flies to the first result
   * Click **“Trova negozi Bitcoin vicino al centro”**

     * The frontend calls `GET /stores` using the map center + a fixed radius
     * Overpass returns OSM elements tagged with `payment:bitcoin=yes`
     * Markers are added to the map, each with a popup showing:

       * store name (if present)
       * OSM ID
       * distance from the center in meters

---

## 📡 API reference (backend)

### `GET /health`

Simple health check.

**Response example:**

```json
{
  "status": "ok",
  "version": "0.1.0"
}
```

---

### `GET /geocode`

Geocodes a text query via Nominatim.

**Query parameters:**

* `query` *(string, required)* – e.g. `"Torino, Italy"`
* `limit` *(int, optional, default=5)* – between 1 and 10

**Example request:**

```bash
curl "http://127.0.0.1:8000/geocode?query=Torino%2C%20Italy"
```

**Example response:**

```json
[
  {
    "display_name": "Torino, Piemonte, Italia",
    "lat": 45.0703,
    "lon": 7.6869
  },
  ...
]
```

---

### `GET /stores`

Searches for Bitcoin-accepting locations around a point via Overpass.

**Query parameters:**

* `lat` *(float, required)* – latitude of the center point
* `lon` *(float, required)* – longitude of the center point
* `radius_m` *(int, optional, default=5000)* – search radius in meters (min 100, max 50000)

The Overpass query filters elements with:

```overpass
["payment:bitcoin"="yes"]
```

and returns nodes, ways, and relations in that area.

**Example request:**

```bash
curl "http://127.0.0.1:8000/stores?lat=45.07&lon=7.69&radius_m=5000"
```

**Example response:**

```json
{
  "center_lat": 45.07,
  "center_lon": 7.69,
  "radius_m": 5000,
  "stores": [
    {
      "id": "node/123456789",
      "name": "Bitcoin Cafe",
      "lat": 45.071,
      "lon": 7.692,
      "osm_type": "node",
      "distance_m": 180.5,
      "tags": {
        "name": "Bitcoin Cafe",
        "payment:bitcoin": "yes",
        "amenity": "cafe"
      }
    }
  ]
}
```

---

## 🧪 Development notes

### Installing new dependencies

To add a new dependency:

```bash
pip install some-package
pip freeze > requirements.txt
```

Commit the updated `requirements.txt` so others can install exactly the same versions.

---

### Running formatting / linting (optional suggestions)

You can optionally use:

* [black](https://github.com/psf/black) for formatting
* [ruff](https://github.com/astral-sh/ruff) for linting

Example:

```bash
pip install black ruff
black app
ruff check app
```

---

## 🏗️ Self-hosting & decentralization

The design aims to be **forkable and self-hostable**:

* You can run your **own Nominatim and Overpass** instances.
* Just point the app to them via `.env` or environment variables:

  * `NOMINATIM_URL`
  * `OVERPASS_URL`
* The frontend communicates only with your backend and doesn’t require any proprietary services.

---

## 📜 License

Choose a license (MIT / Apache-2.0 / GPL-3.0 / etc.) and mention it here.

Example (MIT):

```text
This project is licensed under the MIT License.
See the LICENSE file for details.
```