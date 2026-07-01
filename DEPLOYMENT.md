# PrimeMind AI — Deployment Guide

## Prerequisites

- Python 3.11+
- Node.js 18+ / npm
- PostgreSQL 16+ (production) or SQLite (development)
- Redis 7+ (optional, for caching)
- Google AI API key (for agent LLM calls)

## Development

### Backend

```bash
cd "prime mind/apps/backend"
python -m venv .venv
.venv\Scripts\activate    # Windows
pip install -r requirements.txt
set PYTHONPATH=%CD%
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Verify: `curl http://localhost:8000/health`

### Frontend

```bash
cd "prime mind/apps/frontend"
npm install
set NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
npm run dev
```

Open http://localhost:3000

## Docker (Production-like)

```bash
# From repository root
set SECRET_KEY=your-256-bit-hex-key
set GOOGLE_API_KEY=your-key

docker compose up --build
```

Services:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- PostgreSQL: localhost:5432
- Redis: localhost:6379

## Environment Variables

| Variable | Required | Default | Description |
|---|---|---|---|
| `SECRET_KEY` | **Yes** | `""` | JWT signing key. Generate: `openssl rand -hex 32` |
| `GOOGLE_API_KEY` | **Yes** | `None` | Google AI / Gemini API key |
| `DATABASE_URL` | No | SQLite fallback | PostgreSQL: `postgresql+asyncpg://user:pass@host:5432/db` |
| `CORS_ORIGINS` | No | `["http://localhost:3000"]` | Allowed origins |
| `NEXT_PUBLIC_API_URL` | **Yes** | `http://localhost:8000/api/v1` | Frontend API base URL |
| `LOG_LEVEL` | No | `INFO` | Python logging level |

## Production Checklist

- [ ] Set `SECRET_KEY` to a strong random value
- [ ] Set `GOOGLE_API_KEY` for LLM functionality
- [ ] Configure PostgreSQL with `DATABASE_URL`
- [ ] Set `CORS_ORIGINS` to your production domain
- [ ] Set `DEBUG=false`
- [ ] Run behind a reverse proxy (nginx, Caddy) for HTTPS termination
- [ ] Configure rate limiting (not yet built-in)
- [ ] Add health check monitoring

## Cloud Deployment Options

### Docker Compose (single host)

Suitable for VPS/dedicated server. Use `docker compose up --build -d` with PostgreSQL and Redis containers.

### GCP Cloud Run (recommended)

1. Build and push Docker images to Artifact Registry
2. Deploy backend with Cloud Run (set env vars, min-instances=1)
3. Deploy frontend as static site on Cloud Storage + CDN, or as another Cloud Run service
4. Use Cloud SQL for PostgreSQL
5. Use Memorystore for Redis

### Render / Railway

- Backend: Web Service, start command `uvicorn app.main:app --host 0.0.0.0 --port 8000`
- Frontend: Static Site, build command `npm run build`, publish dir `.next`
- PostgreSQL: Add as managed database

## Troubleshooting

| Issue | Likely Cause | Fix |
|---|---|---|
| Backend 500 on startup | Missing DB driver | Install `asyncpg` or `aiosqlite` |
| "GOOGLE_API_KEY not configured" | LLM calls fail | Set `GOOGLE_API_KEY` in `.env` |
| CORS errors in browser | Wrong `CORS_ORIGINS` | Include frontend URL in origins |
| Frontend API calls return 401 | Trailing slash redirect | Ensure no trailing slash on API URLs |
| Demo creates goal but no agents run | Missing API key | Set `GOOGLE_API_KEY` |
