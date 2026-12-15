# SpotSense Dashboard (Simulation)

A small full-stack portfolio project: a dashboard for **SpotSense**, a startup idea for sensors that detect whether a parking spot is free or occupied.

There are no real sensors. The backend stores the spots in SQLite and a **"Simulate sensors"** endpoint randomly flips some of them, so the dashboard behaves as if live readings were coming in.

![Sensor simulation](docs/screenshots/simulation.gif)

## Features

- Dashboard with a "X of Y spots free" summary and a responsive grid of spot cards
- "Simulate sensors" button that randomly changes spot statuses
- Add a spot (validated label, duplicate labels rejected)
- Spot detail page: toggle free/occupied, rename, delete with an in-page confirmation
- Loading and error states, including a clear message when the backend is not running
- Auto-generated API docs at `/docs`
- Dark theme, mobile friendly, keyboard accessible, respects `prefers-reduced-motion`

## Tech stack

| Part | Technologies |
|---|---|
| Backend | Python, FastAPI, Uvicorn, SQLModel (Pydantic + SQLAlchemy), SQLite |
| Frontend | Vue 3 (Composition API, `<script setup lang="ts">`), TypeScript, Vite, Vue Router |
| Styling | Plain CSS with CSS variables (no UI library) |
| Tests | pytest + FastAPI `TestClient` with an isolated test database |

## Screenshots

| Dashboard | Mobile |
|---|---|
| ![Dashboard](docs/screenshots/dashboard.png) | ![Mobile dashboard](docs/screenshots/dashboard-mobile.png) |

| Spot detail | Delete confirmation |
|---|---|
| ![Spot detail](docs/screenshots/spot-detail.png) | ![Delete confirmation](docs/screenshots/delete-confirmation.png) |

| Validation error | Backend offline |
|---|---|
| ![Duplicate label error](docs/screenshots/add-spot-error.png) | ![Backend offline](docs/screenshots/backend-offline.png) |

API docs:

![API docs](docs/screenshots/api-docs.png)

## Running locally

Requirements: Python 3.11+ and Node.js 20.19+ or 22.12+ (developed with Python 3.15 and Node 24). Works on Linux, macOS and Windows.

Start the backend and the frontend in two separate terminals.

### Backend

**Linux / macOS**

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Windows (PowerShell)**

```powershell
cd backend
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

> If PowerShell blocks `Activate.ps1` ("running scripts is disabled"), run
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or use Command Prompt
> and activate with `.venv\Scripts\activate.bat` instead.

The API runs on http://localhost:8000 and the docs on http://localhost:8000/docs.
On first start it creates `backend/spotsense.db` and adds 8 example spots.

### Frontend

Same commands on every operating system:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

The frontend calls `http://localhost:8000` by default. To use another API address, set `VITE_API_URL`:

| Shell | Command |
|---|---|
| Linux / macOS | `VITE_API_URL=http://localhost:9000 npm run dev` |
| Windows PowerShell | `$env:VITE_API_URL="http://localhost:9000"; npm run dev` |
| Windows Command Prompt | `set "VITE_API_URL=http://localhost:9000" && npm run dev` |

The backend's CORS settings allow the Vite dev server (`localhost:5173`). Add other origins in `backend/app/main.py` if you serve the frontend from somewhere else.

## Tests

Activate the backend's virtual environment first (see above), then:

```bash
cd backend
pytest
```

Each test gets its own temporary SQLite database, so the real `spotsense.db` is never touched.

Type-check and build the frontend (any OS):

```bash
cd frontend
npm run build
```

## API

| Method | Endpoint | Description | Responses |
|---|---|---|---|
| `GET` | `/spots` | List all spots, sorted by label | 200 |
| `GET` | `/spots/{id}` | Get one spot | 200, 404 |
| `POST` | `/spots` | Create a spot | 201, 409 (label exists), 422 (invalid) |
| `PATCH` | `/spots/{id}` | Update the label and/or status | 200, 404, 409, 422 |
| `DELETE` | `/spots/{id}` | Delete a spot | 204, 404 |
| `POST` | `/spots/simulate` | Randomly flip some statuses (30% chance each, at least one) and return all spots | 200 |

A spot looks like this:

```json
{ "id": 1, "label": "A-01", "status": "free" }
```

- `label`: 1–10 characters, letters, numbers and dashes, unique
- `status`: `"free"` or `"occupied"`

## Project structure

```
backend/
  app/
    main.py            FastAPI app, CORS, startup (create tables + seed)
    database.py        SQLite engine, session dependency, seed data
    models.py          Spot table and SpotCreate / SpotUpdate / SpotRead schemas
    routers/spots.py   All /spots endpoints
  tests/               pytest tests with an isolated database
frontend/
  src/
    api/spots.ts       Typed fetch wrapper for the API
    router/index.ts    Routes: / and /spots/:id
    views/             DashboardView, SpotDetailView
    components/        SpotGrid, SpotCard, StatusBadge, AddSpotForm
    styles/main.css    Theme colours (CSS variables) and shared styles
docs/screenshots/      Screenshots used in this README
```
