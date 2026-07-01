<div align="center">
  <img src="docs/images/logo-placeholder.svg" alt="PrimeMind AI" width="180" />
  <h1>PrimeMind AI</h1>
  <p><strong>The Autonomous Enterprise AI Operating System</strong></p>
  <p>
    <a href="#features">Features</a> •
    <a href="#architecture">Architecture</a> •
    <a href="#quick-start">Quick Start</a> •
    <a href="#documentation">Docs</a> •
    <a href="#ai-workflow">AI Workflow</a>
  </p>
  <p>
    <img src="https://img.shields.io/badge/version-1.0.0-blue" alt="Version 1.0.0" />
    <img src="https://img.shields.io/badge/python-3.11%2B-green" alt="Python 3.11+" />
    <img src="https://img.shields.io/badge/node-18%2B-green" alt="Node 18+" />
    <img src="https://img.shields.io/badge/license-MIT-orange" alt="MIT License" />
  </p>
</div>

---

## Overview

PrimeMind AI is a full-stack, multi-agent AI platform that orchestrates specialized autonomous agents to plan, execute, and evaluate complex business goals. Built with **FastAPI**, **Next.js 15**, and **Google ADK**, it provides a production-ready framework for building enterprise-grade AI workflows.

## Problem Statement

Modern enterprises face challenges in coordinating multiple AI agents to work together on complex objectives. Existing solutions lack:
- **Unified orchestration** — no central message bus for inter-agent communication
- **Observability** — limited visibility into agent decision-making
- **Memory persistence** — agents operate without long-term context
- **Consensus-driven decisions** — no mechanism for multi-agent agreement

PrimeMind AI solves these challenges with a modular, event-driven architecture.

## Features

- **Multi-Agent Orchestration** — 8 specialized agents (executive, planner, research, finance, operations, evaluation, reporting, memory) communicate via a central message bus
- **Goal-Driven Workflows** — Define high-level objectives; agents autonomously decompose, plan, and execute
- **Memory System** — 7 memory types (conversation, long-term, knowledge, episodic, semantic, procedural, insight) for persistent agent context
- **Consensus Engine** — Aggregate agent opinions into ranked decisions
- **Knowledge Graph** — Entity relationship management with REST API
- **Observability Dashboard** — Real-time agent metrics, message bus monitoring, and audit logs
- **JWT Authentication** — Secure access/refresh token flow with bcrypt password hashing
- **Full REST API** — 23+ endpoints for goals, tasks, agents, memory, reports, evaluation, demo
- **Modern Frontend** — Next.js 15 with React 19, Radix UI, Tailwind CSS, Recharts

## Screenshots

> Screenshots coming soon. Below are placeholder descriptions of the key views.

| Page | Description |
|------|-------------|
| **Dashboard** | Overview of goals, tasks, recent activity, and agent metrics |
| **Goals** | Goal management with status tracking and progress bars |
| **Tasks** | Task lists with assigned agents, execution order, and status |
| **Workforce** | Agent configurations, status, and performance metrics |
| **Reports** | Generated reports with metrics and export options |
| **Analytics** | Charts and data visualizations for agent performance |
| **Knowledge Graph** | Entity relationship browser |
| **Memory** | Memory entries organized by type and timestamp |
| **Evaluation** | Agent output quality scores and feedback |
| **Observability** | Real-time logs, metrics, and message bus events |
| **Demo** | Interactive demo to showcase agent collaboration |

## Architecture

![System Architecture](docs/diagrams/system-architecture.svg)

The system follows a modular, event-driven architecture:

```
Frontend (Next.js 15) ──HTTP──► Backend (FastAPI)
                                    │
                              ┌─────┴─────┐
                              │ Message Bus│
                              └─────┬─────┘
                                    │
        ┌──────────┬──────────┬─────┴─────┬──────────┬──────────┐
        │          │          │           │          │          │
   Executive   Planner   Research    Finance   Operations  Evaluation
                                                          Reporting
                                                           Memory
                                    │
                              ┌─────┴─────┐
                              │ Consensus  │
                              │  Engine    │
                              └───────────┘
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed system design and Mermaid diagrams.

## Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | Next.js 15, React 19, TypeScript | Server-side rendered UI |
| **Styling** | Tailwind CSS, Radix UI, Framer Motion | Responsive, accessible components |
| **Charts** | Recharts | Data visualization |
| **Backend** | Python 3.11+, FastAPI | High-performance async API |
| **ORM** | SQLAlchemy 2.0 (async) | Database access |
| **AI Framework** | Google ADK | Multi-agent system |
| **LLM** | Gemini | AI model integration |
| **Database** | PostgreSQL / SQLite | Data persistence |
| **Auth** | python-jose, bcrypt | JWT authentication |
| **DevOps** | Docker, Docker Compose | Containerization |

## Project Structure

```
prime-mind-ai/
├── prime mind/
│   └── apps/
│       ├── backend/
│       │   └── app/
│       │       ├── agents/          # AI agent modules (8 agents + message bus)
│       │       ├── api/             # REST API route handlers (12 modules)
│       │       ├── core/            # Configuration, database, security, dependencies
│       │       ├── memory/          # Memory storage implementations
│       │       ├── models/          # SQLAlchemy ORM models (12 models)
│       │       ├── schemas/         # Pydantic request/response schemas
│       │       ├── services/        # Business logic layer
│       │       ├── tools/           # Agent tools and utilities
│       │       └── workers/         # Background task processing
│       └── frontend/
│           └── src/
│               ├── app/             # Next.js app router pages (14 routes)
│               ├── components/      # Reusable UI components
│               └── lib/             # API client, utilities
├── docs/
│   ├── diagrams/                    # Architecture diagrams (SVG/Mermaid)
│   └── images/                      # Screenshots and assets
├── .github/
│   └── workflows/                   # GitHub Actions CI
├── docker-compose.yml               # Full-stack deployment
├── .env.example                     # Environment configuration template
├── .gitignore
├── README.md
├── ARCHITECTURE.md
├── API.md
├── CHANGELOG.md
├── CONTRIBUTING.md
├── DEMO_GUIDE.md
├── DEPLOYMENT.md
├── LICENSE
├── RELEASE.md
└── TESTING.md
```

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- npm

### Installation

```bash
# Clone the repository
git clone https://github.com/siddhant19saraf-spec/prime-mind-ai.git
cd prime-mind-ai

# Set up backend
cd "prime mind/apps/backend"
pip install -r requirements.txt

# Set up frontend
cd ../frontend
npm install
```

### Running Locally

**Terminal 1 — Backend:**

```bash
cd "prime mind/apps/backend"
set PYTHONPATH=%CD%
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

**Terminal 2 — Frontend:**

```bash
cd "prime mind/apps/frontend"
set NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
npm run dev
```

Open **http://localhost:3000** — register an account and explore.

### Docker

```bash
# From repository root
set SECRET_KEY=your-256-bit-hex
docker compose up --build
```

Services:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- PostgreSQL: localhost:5432
- Redis: localhost:6379

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `SECRET_KEY` | **Yes** | `""` | JWT signing key (`openssl rand -hex 32`) |
| `GOOGLE_API_KEY` | **Yes** | `None` | Google AI / Gemini API key |
| `DATABASE_URL` | No | SQLite fallback | PostgreSQL connection string |
| `CORS_ORIGINS` | No | `["http://localhost:3000"]` | Allowed origins |
| `NEXT_PUBLIC_API_URL` | **Yes** | `http://localhost:8000/api/v1` | API base URL for frontend |
| `LOG_LEVEL` | No | `INFO` | Logging verbosity |

See [.env.example](.env.example) for all available variables.

## AI Workflow

### Agent Communication

The system uses a **publish/subscribe message bus** for inter-agent communication:

1. **Executive Agent** receives a goal → publishes `goal_created` event
2. **Planner Agent** subscribes → generates a step-by-step plan → publishes `plan_ready`
3. **Research / Finance / Operations Agents** execute plan steps → publish results
4. **Evaluation Agent** scores outputs → publishes `evaluation_complete`
5. **Reporting Agent** synthesizes results → publishes `report_ready`
6. **Memory Agent** persists context across sessions

### Google ADK Integration

PrimeMind uses Google Agent Development Kit (ADK) for building and managing agents. Each agent is an independent module with:
- Defined capabilities and constraints
- Message bus subscription handlers
- Task execution pipelines

### Consensus Engine

When agents disagree on a decision, the **consensus engine** aggregates responses using weighted scoring:

```
Input: Multiple agent opinions
  ↓
Weighted scoring by agent confidence
  ↓
Ranked decision output
```

### Knowledge Graph

The knowledge graph API manages entities and relationships, providing:

- Entity CRUD operations
- Relationship mapping
- Contextual retrieval for agents

### Memory System

Seven memory types provide persistent context:

| Type | Purpose |
|------|---------|
| `CONVERSATION` | Dialogue history |
| `LONG_TERM` | Persistent knowledge |
| `KNOWLEDGE` | Factual information |
| `EPISODIC` | Past experiences |
| `SEMANTIC` | Concept relationships |
| `PROCEDURAL` | Process workflows |
| `INSIGHT` | Derived conclusions |

### Observability

The observability subsystem provides full visibility into agent operations:

- **Request Logs** — Timestamped audit trail of all operations
- **Agent Metrics** — Performance, success rate, processing time per agent
- **Message Bus** — All inter-agent communications with status and confidence scores

## API Documentation

All REST API endpoints are documented via OpenAPI/Swagger:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

See [API.md](API.md) for the complete endpoint reference.

### Core Endpoints

| Group | Endpoints | Description |
|-------|-----------|-------------|
| Auth | `POST /auth/register`, `POST /auth/login`, `GET /auth/me` | Authentication |
| Goals | `GET/POST /goals`, `GET/PATCH/DELETE /goals/{id}` | Goal management |
| Tasks | `GET/POST /tasks`, `GET/PATCH /tasks/{id}` | Task management |
| Agents | `GET /agents`, `POST /agents/message` | Agent interaction |
| Memory | `GET/POST /memory` | Memory storage |
| Reports | `GET /reports`, `POST /reports/generate` | Report generation |
| Dashboard | `GET /dashboard` | Aggregated metrics |
| Demo | `POST /demo/run`, `GET /demo/status/{id}` | Interactive demo |

## Future Roadmap

- [x] Multi-agent architecture with message bus
- [x] JWT authentication and authorization
- [x] Memory persistence with multiple types
- [x] Knowledge graph API
- [x] Observability dashboard
- [ ] Streaming agent responses (SSE/WebSocket)
- [ ] Human-in-the-loop approval
- [ ] File upload and document processing
- [ ] Web browsing capability for agents
- [ ] CI/CD pipeline with GitHub Actions
- [ ] Automated test suite
- [ ] Rate limiting and API key management
- [ ] Cloud deployment to GCP / AWS

## License

Distributed under the MIT License. See [LICENSE](LICENSE) for more information.

## Acknowledgements

- **Google ADK** — Agent Development Kit for multi-agent orchestration
- **FastAPI** — High-performance Python web framework
- **Next.js** — React framework for production
- **Radix UI** — Accessible UI primitives
- **SQLAlchemy** — Python ORM
- **Tailwind CSS** — Utility-first CSS framework

---

<div align="center">
  <p>Built with ❤️ by Siddhant Saraf</p>
  <p>
    <a href="https://github.com/siddhant19saraf-spec/prime-mind-ai">GitHub</a> •
    <a href="https://github.com/siddhant19saraf-spec/prime-mind-ai/issues">Report Bug</a> •
    <a href="https://github.com/siddhant19saraf-spec/prime-mind-ai/issues">Request Feature</a>
  </p>
</div>
