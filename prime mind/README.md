# PrimeMind AI

**The Autonomous Enterprise AI Operating System**

PrimeMind AI is an enterprise-grade multi-agent AI platform that autonomously plans, executes, evaluates, and reports on business goals. It is not a chatbot — it is an AI workforce that coordinates 13 specialist agents to achieve objectives end-to-end.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    PrimeMind AI Platform                      │
├──────────────┬───────────────────────────┬──────────────────┤
│   Frontend   │        Backend            │     Agents       │
│   (Next.js)  │      (FastAPI)            │   (Google ADK)   │
├──────────────┼───────────────────────────┼──────────────────┤
│  Dashboard   │  REST API / Auth          │  Executive       │
│  Goals       │  SQLAlchemy / PostgreSQL  │  Planner         │
│  Tasks       │  Redis Cache             │  Research        │
│  Workforce   │  JWT Security            │  Finance         │
│  Reports     │  OpenTelemetry           │  Evaluation      │
│  Analytics   │  Structured Logging      │  Reporting       │
│  Knowledge   │                          │  Memory          │
│  Memory      │                          │  + 7 more agents │
│  Evaluation  │                          │                  │
│  Settings    │                          │                  │
└──────────────┴───────────────────────────┴──────────────────┘
```

## Key Features

- **Multi-Agent AI Workforce**: 13 specialist agents that collaborate autonomously
- **Goal-Driven Execution**: One business objective → automatic planning → execution → evaluation → report
- **Long-Term Memory**: Persistent knowledge storage across sessions
- **Executive Reports**: Auto-generated summaries with metrics and recommendations
- **Quality Evaluation**: Built-in evaluation framework (accuracy, completeness, quality)
- **Enterprise Security**: JWT authentication, RBAC, rate limiting
- **Observability**: Structured logging, tracing, performance metrics
- **Modern Frontend**: Next.js 15, TailwindCSS, shadcn/ui, Framer Motion
- **Deployment Ready**: Docker, Docker Compose, GitHub Actions CI/CD

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 15, React 19, TypeScript, TailwindCSS, shadcn/ui, Framer Motion |
| Backend | FastAPI, Python 3.11+, Google ADK, SQLAlchemy, Pydantic |
| Database | PostgreSQL 16, Redis 7 |
| AI | Google ADK, Gemini, Google Search |
| Security | JWT, bcrypt, RBAC |
| Observability | OpenTelemetry, Structured Logging |
| Deployment | Docker, Docker Compose, GitHub Actions |

## Project Structure

```
primemind-ai/
├── apps/
│   ├── backend/           # FastAPI + Google ADK backend
│   │   ├── app/
│   │   │   ├── api/       # REST API endpoints
│   │   │   ├── core/      # Config, database, security
│   │   │   ├── models/    # SQLAlchemy models
│   │   │   ├── schemas/   # Pydantic schemas
│   │   │   ├── services/  # Business logic
│   │   │   ├── agents/    # Google ADK agent implementations
│   │   │   ├── memory/    # Memory system
│   │   │   └── tools/     # Utility tools
│   │   └── Dockerfile
│   └── frontend/          # Next.js frontend
│       ├── src/
│       │   ├── app/       # App router pages
│       │   ├── components/ # UI and layout components
│       │   └── lib/       # API client and utilities
│       └── Dockerfile
├── docker-compose.yml
├── .github/workflows/
└── docs/
```

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 20+
- Docker and Docker Compose (optional)
- PostgreSQL 16 (or use Docker)
- Redis 7 (or use Docker)
- Google AI API key (for Gemini features)

### Local Development

1. **Clone the repository**

   ```bash
   git clone <repository-url>
   cd primemind-ai
   ```

2. **Backend setup**

   ```bash
   cd apps/backend
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   cp .env.example .env
   # Edit .env with your database URL and Google API key
   uvicorn app.main:app --reload --port 8000
   ```

3. **Frontend setup**

   ```bash
   cd apps/frontend
   npm install
   npm run dev
   ```

4. **Open the app**

   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### Docker Setup

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Register new user |
| POST | `/api/v1/auth/login` | Login |
| POST | `/api/v1/auth/refresh` | Refresh token |
| GET | `/api/v1/auth/me` | Get current user |
| GET | `/api/v1/dashboard` | Dashboard metrics |
| GET/POST | `/api/v1/goals` | List/Create goals |
| GET/PATCH/DELETE | `/api/v1/goals/{id}` | Goal CRUD |
| GET/POST | `/api/v1/tasks` | List/Create tasks |
| GET/PATCH | `/api/v1/tasks/{id}` | Task CRUD |
| GET | `/api/v1/agents` | List agents |
| POST | `/api/v1/agents/message` | Send agent message |
| GET/POST | `/api/v1/memory` | List/Create memories |
| POST | `/api/v1/memory/search` | Search memories |
| GET | `/api/v1/reports` | List reports |
| POST | `/api/v1/reports/generate` | Generate report |
| GET | `/api/v1/evaluation` | List evaluations |
| POST | `/api/v1/workflow/execute` | Execute goal workflow |
| GET | `/api/v1/workflow/status/{id}` | Workflow status |

## Multi-Agent System

| Agent | Role |
|-------|------|
| **Executive Agent** | Coordinates the AI workforce, makes strategic decisions |
| **Planner Agent** | Decomposes goals into actionable task plans |
| **Research Agent** | Gathers market intelligence and data |
| **Finance Agent** | Financial analysis and projections |
| **Sales Agent** | Sales analysis and revenue forecasting |
| **Marketing Agent** | Campaign planning and brand strategy |
| **Operations Agent** | Process optimization and resource planning |
| **Security Agent** | Security assessment and compliance |
| **Knowledge Agent** | Best practices and information management |
| **Memory Agent** | Long-term memory and knowledge storage |
| **Evaluation Agent** | Quality assessment and performance review |
| **Reporting Agent** | Executive report generation |
| **Deployment Agent** | Implementation and rollout management |

## License

MIT
