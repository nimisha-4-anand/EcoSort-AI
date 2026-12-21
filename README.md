# EcoSort AI

EcoSort AI is a full-stack waste segregation assistant with a centralized Python tool execution engine, persistent SQLite storage, real-time updates, and a responsive React interface.

## Features

- Smart waste classification for supported sample materials
- Waste category knowledge search
- Disposal guide with hazardous-waste cautions
- Recycling eligibility checker
- Structured tool calls, authorization, validation, retries, and approved fallback
- Persistent interaction and tool execution logs
- Database-driven dashboard, history, analytics, and CSV export
- FastAPI WebSocket notifications with frontend polling fallback
- Responsive desktop/mobile navigation

## Project structure

```text
backend/
  app/
    main.py             FastAPI REST and WebSocket endpoints
    database.py         SQLite/SQLAlchemy configuration
    models.py           Six persistent database tables
    schemas.py          Pydantic request/response schemas
    engine.py           Tool selection, validation, retries, fallback
    registry.py         Tool registry, descriptions, authorization list
    security.py         Authorization and prompt-injection checks
    tools/              Four independent tools and sample knowledge
  tests/test_ecosort.py
  requirements.txt
frontend/
  src/App.tsx           All nine functional pages
  src/api.ts            API client
  src/styles.css        Responsive design
  package.json
```

## Requirements

- Python 3.11+
- Node.js 20+ and npm

## Start the backend

```powershell
cd C:\Users\Admin\Desktop\SolidWasteManagement\backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

The database is created automatically at `backend/ecosort.db` and seeded with sample data.

## Start the frontend

In a second terminal:

```powershell
cd C:\Users\Admin\Desktop\SolidWasteManagement\frontend
npm install
npm run dev -- --host 127.0.0.1
```

Open `http://127.0.0.1:5173`.

## Production frontend build

The project includes Rollup's WebAssembly fallback for Windows environments where native binaries are blocked:

```powershell
cd C:\Users\Admin\Desktop\SolidWasteManagement\frontend
$env:ROLLUP_SKIP_NATIVE='true'
npm run build
```

## Run tests

```powershell
cd C:\Users\Admin\Desktop\SolidWasteManagement\backend
python -m pytest -q
```

The test suite covers health/database initialization, classification, unsupported items, prompt injection, unknown tool rejection, and all four tools.

## API endpoints

- `POST /api/classify`
- `POST /api/knowledge/search`
- `POST /api/disposal/guide`
- `POST /api/recycling/check`
- `GET /api/dashboard/stats`
- `GET /api/history`
- `GET /api/logs`
- `GET /api/analytics`
- `GET /api/health`
- `WS /ws`

## Database tables

1. `waste_items`
2. `waste_categories`
3. `classification_history`
4. `interaction_logs`
5. `tool_execution_logs`
6. `recycling_information`

## Known limitations

- Waste data is realistic sample knowledge, not a municipal rule database.
- Local disposal rules must be confirmed with the relevant authority.
- Image recognition is intentionally not claimed because no reliable image model is included.
- The frontend polls every five seconds as a fallback, while WebSocket events provide immediate classification notifications.

