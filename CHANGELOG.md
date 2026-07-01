# Changelog

## v1.0.0 (2026-07-01)

### Repository Release
- Published to GitHub under MIT License
- Complete documentation suite (README, ARCHITECTURE, API, DEPLOYMENT, TESTING, DEMO_GUIDE, CONTRIBUTING, CHANGELOG, RELEASE)
- Mermaid architecture diagrams (system, agent workflow, database ER, deployment, auth flow, memory flow, knowledge graph, sequence)
- GitHub configuration (issue templates, PR template, CI workflow, Dependabot)
- Screenshot placeholders for README
- Docker Compose for full-stack deployment
- Consolidated .env.example with all environment variables

## v0.1.0 (2026-07-01)

### Features
- Next.js 15 frontend with 14 routes (landing, auth, dashboard, goals, tasks, workforce, reports, analytics, knowledge, memory, evaluation, settings, demo)
- FastAPI backend with 23+ REST endpoints organized across 12 route modules
- Modular multi-agent system: executive, planner, research, finance, operations, evaluation, reporting, memory agents
- Message bus for inter-agent communication with publish/subscribe pattern
- Consensus engine for multi-agent decision aggregation
- JWT-based authentication with access/refresh token flow
- Memory store with 7 memory types (conversation, long-term, knowledge, episodic, semantic, procedural, insight)
- Observability subsystem: request logging, agent metrics, message bus monitoring
- Knowledge graph with API endpoints
- Demo endpoint for quick-start evaluation

### Bug Fixes
- Fixed trailing-slash redirect stripping auth header (8 route files updated)
- Fixed `MemoryType` enum missing "insight" causing 500 on memory creation
- Fixed `TaskType` enum missing "test"/"verification" causing 500 on task creation
- Fixed demo background task sharing SQLAlchemy session causing silent rollback
- Fixed duplicate `import uuid` in tasks.py

### Known Issues
- LLM calls fail without `GOOGLE_API_KEY` — set in `.env` to enable autonomous agent execution
- SQLite in-use by default — switch to PostgreSQL for production
- `SECRET_KEY` defaults to empty string — JWT tokens not properly signed without configuration
- Frontend CRUD forms (create/edit) not wired for goals, tasks, workforce, memory
- No automated test suite
- No CI/CD pipeline

### Notes
- All 14 frontend routes verified: HTTP 200
- All 23 API endpoints verified: correct HTTP status codes (200, 201, 204, 401, 403, 404)
- Zero 422 or 500 errors across all test paths
- Built with Python 3.11+, Node.js 20+, Google ADK
