# PrimeMind AI Architecture

## System Overview

PrimeMind AI is built on a clean microservices architecture with three main components:

1. **Frontend (Next.js)**: Modern React-based UI with server-side rendering
2. **Backend (FastAPI)**: Python-based REST API with Google ADK integration
3. **Data Layer**: PostgreSQL + Redis for persistence and caching

## Architecture Diagram

```
┌─────────────┐     ┌──────────────┐     ┌──────────────┐
│   Next.js    │────▶│   FastAPI    │────▶│  PostgreSQL  │
│   Frontend   │     │   Backend    │     │  Database    │
└─────────────┘     └──────┬───────┘     └──────────────┘
                           │                     ▲
                           ▼                     │
                    ┌──────────────┐     ┌───────┴───────┐
                    │  Google ADK  │     │     Redis     │
                    │  Multi-Agent │     │     Cache     │
                    │  System      │     │               │
                    └──────────────┘     └───────────────┘
```

## Component Communication

- **Frontend ↔ Backend**: REST API with JWT authentication
- **Backend ↔ Database**: SQLAlchemy async with asyncpg
- **Backend ↔ Cache**: Redis for session store and rate limiting
- **Backend ↔ AI**: Google ADK for agent orchestration
- **Agents ↔ Agents**: Structured message passing via orchestrator

## Data Flow

1. User submits a business goal via the frontend
2. Goal is stored in PostgreSQL and queued for execution
3. Agent Orchestrator invokes Planner Agent to decompose goal
4. Tasks are distributed to specialist agents (parallel/sequential)
5. Evaluation Agent assesses quality of outputs
6. Memory Agent stores insights in long-term memory
7. Reporting Agent generates executive report
8. Dashboard is updated with real-time metrics
