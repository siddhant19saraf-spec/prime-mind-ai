# PrimeMind AI — Testing Guide

## Manual Verification

### Route Tests

All 14 frontend routes load successfully (HTTP 200):

| Page | URL |
|---|---|
| Landing | `/` |
| Login | `/login` |
| Register | `/register` |
| Dashboard | `/dashboard` |
| Goals | `/goals` |
| Tasks | `/tasks` |
| Workforce | `/workforce` |
| Reports | `/reports` |
| Analytics | `/analytics` |
| Knowledge | `/knowledge` |
| Memory | `/memory` |
| Evaluation | `/evaluation` |
| Settings | `/settings` |
| Demo | `/demo` |

### API Endpoint Tests

All 23 API endpoints return correct HTTP codes:

```bash
# Health check (no auth)
curl http://localhost:8000/health

# Auth flow
curl -X POST http://localhost:8000/api/v1/auth/register -H "Content-Type: application/json" -d "{\"email\":\"test@test.com\",\"password\":\"Test123!@#\",\"name\":\"Tester\"}"
curl -X POST http://localhost:8000/api/v1/auth/login -H "Content-Type: application/json" -d "{\"email\":\"test@test.com\",\"password\":\"Test123!@#\"}"
TOKEN=$(curl -s -X POST ... | python -c "import sys,json;print(json.load(sys.stdin)['access_token'])")

# CRUD operations
curl -H "Authorization: Bearer $TOKEN" http://localhost:8000/api/v1/goals
curl -H "Authorization: Bearer $TOKEN" -X POST http://localhost:8000/api/v1/goals -H "Content-Type: application/json" ...
```

## Expected Status Codes

- `200` — Read/list operations succeed
- `201` — Create operations succeed
- `204` — Delete operations succeed
- `401` — Missing/expired/invalid token
- `403` — Cross-user resource access
- `404` — Non-existent resource
- `422` — Validation errors (malformed input)

## Future: Automated Testing

No automated test framework is configured yet. Recommended approach:

```bash
# Backend tests
cd "prime mind/apps/backend"
pip install pytest httpx pytest-asyncio
pytest tests/

# Frontend tests
cd "prime mind/apps/frontend"
npm install --save-dev vitest @testing-library/react
npx vitest run
```

### Test Categories Needed

- **Unit tests** — Model validation, schema serialization, utility functions
- **Integration tests** — API endpoint CRUD flows with test database
- **E2E tests** — Frontend routing, auth flows, page rendering
- **Agent tests** — Message bus publish/subscribe, consensus engine
