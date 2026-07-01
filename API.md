# PrimeMind AI — API Reference

Base URL: `http://localhost:8000/api/v1`

Authentication: `Authorization: Bearer <token>` (JWT)

## Authentication

### `POST /auth/register`
Register a new user account.

```json
{ "email": "user@example.com", "password": "securepass123", "name": "Alice" }
```
→ `201` `{ "id", "email", "name", "created_at" }`

### `POST /auth/login`
Log in and receive JWT tokens.

```json
{ "email": "user@example.com", "password": "securepass123" }
```
→ `200` `{ "access_token", "refresh_token", "token_type": "bearer" }`

### `GET /auth/me`
Get current user profile. *(Auth required)*
→ `200` `{ "id", "email", "name", "created_at" }`

### `POST /auth/refresh`
Refresh an expired access token.

```json
{ "refresh_token": "..." }
```
→ `200` `{ "access_token", "refresh_token", "token_type": "bearer" }`

## Goals

### `GET /goals` — List goals *(Auth required)*
→ `200` `[{ "id", "title", "description", "status", "goal_type", "project_id", "user_id", "created_at" }]`

### `POST /goals` — Create a goal
```json
{ "title": "Launch campaign", "description": "...", "goal_type": "strategic", "project_id": "uuid" }
```
→ `201` `{ "id", ... }`

### `GET /goals/{id}` — Get goal details
→ `200` `{ "id", "title", ..., "tasks": [...] }`

### `PATCH /goals/{id}` — Update goal
→ `200` `{ "id", ... }`

### `DELETE /goals/{id}` — Delete goal
→ `204` *(No Content)*

## Tasks

### `GET /tasks` — List tasks
→ `200` `[{ "id", "title", "description", "status", "task_type", "goal_id", "assigned_agent", ... }]`

### `POST /tasks` — Create a task
```json
{ "title": "Research competitors", "task_type": "research", "goal_id": "uuid" }
```
→ `201` `{ "id", ... }`

### `GET /tasks/{id}` — Get task details
→ `200` `{ "id", ... }`

### `PATCH /tasks/{id}` — Update task
→ `200` `{ "id", ... }`

## Agents

### `GET /agents` — List agents
→ `200` `[{ "id", "name", "agent_type", "status", "config", ... }]`

### `POST /agents/message` — Send message to an agent
```json
{ "agent_id": "uuid", "message": "Analyze Q3 data", "context": {} }
```
→ `200` `{ "response", "agent_id", "processing_time" }`

## Memory

### `GET /memory` — List memory entries
→ `200` `[{ "id", "content", "memory_type", "user_id", "created_at" }]`

### `POST /memory` — Store a memory
```json
{ "content": "User prefers dark mode", "memory_type": "insight", "user_id": "uuid" }
```
→ `201` `{ "id", ... }`

## Dashboard

### `GET /dashboard` — Dashboard summary
→ `200` `{ "total_goals", "total_tasks", "active_goals", "completed_tasks", "recent_activity": [...] }`

## Reports

### `GET /reports` — List reports
→ `200` `[{ "id", "title", "report_type", "status", "metrics", ... }]`

### `GET /reports/{id}` — Get report details
→ `200` `{ "id", ... }`

### `POST /reports/generate` — Generate a new report
→ `200` `{ "id", "status": "generating", ... }`

### `POST /reports/{id}/export` — Export report
→ `200` `{ "download_url", "format" }`

## Evaluation

### `GET /evaluation` — List evaluation results
→ `200` `[{ "id", "agent_id", "score", "feedback", "evaluated_at" }]`

## Workflow

### `POST /workflow/execute` — Execute a workflow
```json
{ "goal_id": "uuid", "steps": [...] }
```
→ `200` `{ "workflow_id", "status": "running" }`

## Observability

### `GET /observability/logs` — System logs
Query params: `agent_id`, `level`, `limit`, `offset`
→ `200` `[{ "timestamp", "level", "message", "agent_id", ... }]`

### `GET /observability/agent-metrics` — Agent performance metrics
→ `200` `[{ "agent_id", "agent_name", "total_tasks", "avg_processing_time", "success_rate", ... }]`

### `GET /observability/message-bus` — Message bus events
→ `200` `[{ "event_type", "source_agent_id", "payload", "timestamp", ... }]`

## Knowledge Graph

### `GET /knowledge-graph` — List knowledge entities
→ `200` `[{ "id", "entity_type", "name", "properties", "relationships": [...] }]`

## Advanced Reports

### `GET /advanced-reports` — List advanced reports
→ `200` `[...]`

### `POST /advanced-reports/generate` — Generate advanced report
→ `200` `{ "id", ... }`

## Demo

### `POST /demo/run` — Run demo workflow
Creates a demo organization, project, goal, and returns immediately.
```json
{ "goal_title": "Optional custom title" }
```
→ `200` `{ "goal_id", "organization_id", "project_id", "message" }`

### `GET /demo/status/{goal_id}` — Check demo status
→ `200` `{ "goal_id", "status", "tasks": [...], "progress": "..." }`

## Health

### `GET /health` *(no auth)*
→ `200` `{ "status": "healthy", "app": "PrimeMind AI", "version": "0.1.0" }`

## HTTP Status Codes

| Code | Meaning |
|---|---|
| 200 | Success |
| 201 | Created |
| 204 | Deleted (no content) |
| 401 | Unauthorized (missing/expired token) |
| 403 | Forbidden (cross-user access) |
| 404 | Not Found |
| 422 | Validation Error |
| 500 | Internal Server Error |
