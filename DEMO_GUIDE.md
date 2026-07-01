# PrimeMind AI — Demo Guide

## Overview

The demo endpoint (`POST /demo/run`) creates a complete evaluation environment: organization → project → goal → tasks in a single request. This lets you explore the platform without manually creating each entity.

## Quick Demo

### 1. Start the application

```bash
# Terminal 1: Backend
cd "prime mind/apps/backend"
set PYTHONPATH=%CD%
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2: Frontend
cd "prime mind/apps/frontend"
npm run dev
```

### 2. Register and log in

Open http://localhost:3000 → Register → Log in

### 3. Run the demo via API

```bash
# Get auth token
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"your@email.com","password":"yourpass"}' | python -c "import sys,json;print(json.load(sys.stdin)['access_token'])")

# Run demo
curl -X POST http://localhost:8000/api/v1/demo/run \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"goal_title":"Market Expansion Strategy"}'
```

### 4. Explore the UI

- **Dashboard** — Overview of goals, tasks, activity
- **Goals** — View the demo goal (auto-created)
- **Tasks** — View tasks created for the demo goal
- **Memory** — Memory entries (if storing via demo)
- **Reports** — Generated reports
- **Observability** → Logs, Agent Metrics, Message Bus

## What to Expect

| Action | Result |
|---|---|
| `POST /demo/run` | Returns goal_id, org_id, project_id immediately |
| `GET /demo/status/{goal_id}` | Shows goal status and tasks |
| Browse frontend pages | All 14 routes load with auth |
| API CRUD operations | Create, read, update, delete goals/tasks/memory |

## Auto-created Entities

The demo endpoint creates:
1. **Organization** — Demo organization
2. **Project** — Demo project under the organization
3. **Goal** — A goal titled "Market Expansion Strategy" (or your custom title)
4. **Tasks** — Sample tasks associated with the goal

## Known Limitations

| Limitation | Details |
|---|---|
| **No AI agent execution** | Autonomous agent loop requires `GOOGLE_API_KEY`. Without it, the demo creates entities but agents do not process goals. |
| **SQLite storage** | Default storage is SQLite. Switch to PostgreSQL for concurrent multi-user demos. |
| **JWT signing** | `SECRET_KEY` defaults to empty. Generated tokens are not cryptographically signed. Set in `.env` for proper auth. |
| **Frontend CRUD forms** | Goals, tasks, workforce, and memory pages have read-only displays with no create/edit forms wired. |
