# Database Schema

## Entity Relationship Diagram

```
users ──┬── organization_members ──── organizations
        │
        ├── goals ──── tasks
        │     │
        │     ├── reports
        │     ├── evaluation_results
        │     └── knowledge_entities
        │
        ├── sessions
        │
        └── memory_store
```

## Tables

### users
- `id` UUID PRIMARY KEY
- `email` VARCHAR(255) UNIQUE
- `password_hash` VARCHAR(255)
- `full_name` VARCHAR(255)
- `avatar_url` VARCHAR(512) NULLABLE
- `role` ENUM (admin, member, viewer)
- `is_active` BOOLEAN
- `is_superuser` BOOLEAN
- `preferences` VARCHAR(2048) NULLABLE
- `created_at` TIMESTAMPTZ
- `updated_at` TIMESTAMPTZ

### organizations
- `id` UUID PRIMARY KEY
- `name` VARCHAR(255)
- `slug` VARCHAR(255) UNIQUE
- `logo_url` VARCHAR(512) NULLABLE
- `settings` TEXT NULLABLE
- `created_at` TIMESTAMPTZ
- `updated_at` TIMESTAMPTZ

### organization_members
- `id` UUID PRIMARY KEY
- `organization_id` UUID FK → organizations
- `user_id` UUID FK → users
- `role` ENUM (owner, admin, member)
- `joined_at` TIMESTAMPTZ

### projects
- `id` UUID PRIMARY KEY
- `organization_id` UUID FK → organizations
- `name` VARCHAR(255)
- `description` TEXT NULLABLE
- `status` ENUM (active, archived, completed)
- `created_by` UUID FK → users

### goals
- `id` UUID PRIMARY KEY
- `project_id` UUID FK → projects
- `owner_id` UUID FK → users
- `title` VARCHAR(255)
- `description` TEXT NULLABLE
- `status` ENUM (pending, planning, in_progress, evaluating, completed, failed)
- `priority` ENUM (low, medium, high, critical)
- `progress` FLOAT
- `target_metric` VARCHAR(255) NULLABLE
- `target_value` FLOAT NULLABLE
- `current_value` FLOAT NULLABLE
- `deadline` TIMESTAMPTZ NULLABLE
- `execution_plan` TEXT NULLABLE

### tasks
- `id` UUID PRIMARY KEY
- `goal_id` UUID FK → goals
- `parent_task_id` UUID FK → tasks (self-referential)
- `assigned_agent` VARCHAR(100)
- `title` VARCHAR(255)
- `description` TEXT NULLABLE
- `task_type` ENUM (research, analysis, generation, evaluation, execution, review)
- `status` ENUM (pending, assigned, in_progress, reviewing, completed, failed, blocked)
- `priority` INTEGER
- `progress` FLOAT
- `input_data` TEXT NULLABLE
- `output_data` TEXT NULLABLE
- `dependencies` JSON NULLABLE
- `execution_order` INTEGER

### agents
- `id` UUID PRIMARY KEY
- `name` VARCHAR(100)
- `agent_type` ENUM (executive, planner, research, finance, sales, marketing, operations, security, knowledge, memory, evaluation, reporting, deployment)
- `status` ENUM (idle, working, paused, error, offline)
- `model` VARCHAR(100)
- `configuration` JSON NULLABLE
- `total_tasks` INTEGER
- `successful_tasks` INTEGER
- `failed_tasks` INTEGER
- `avg_response_time` FLOAT NULLABLE

### memory_store
- `id` UUID PRIMARY KEY
- `user_id` UUID FK → users
- `session_id` UUID FK → sessions
- `agent_id` UUID FK → agents
- `memory_type` ENUM (conversation, long_term, knowledge, episodic, semantic, procedural)
- `key` VARCHAR(255)
- `content` TEXT
- `summary` TEXT NULLABLE
- `embedding` JSON NULLABLE
- `importance_score` FLOAT
- `access_count` INTEGER

### knowledge_entities
- `id` UUID PRIMARY KEY
- `organization_id` UUID FK → organizations
- `goal_id` UUID FK → goals
- `title` VARCHAR(255)
- `content` TEXT
- `knowledge_type` ENUM (document, insight, best_practice, metric, decision, learned)
- `source` VARCHAR(255) NULLABLE
- `tags` JSON NULLABLE
- `is_verified` BOOLEAN

### reports
- `id` UUID PRIMARY KEY
- `goal_id` UUID FK → goals
- `organization_id` UUID FK → organizations
- `created_by` UUID FK → users
- `title` VARCHAR(255)
- `report_type` ENUM (executive_summary, business_insights, kpi_report, goal_review, agent_performance, memory_insights, custom)
- `format` ENUM (markdown, pdf, dashboard, json)
- `content` TEXT
- `metrics` JSON NULLABLE
- `recommendations` JSON NULLABLE
- `action_items` JSON NULLABLE

### evaluation_results
- `id` UUID PRIMARY KEY
- `goal_id` UUID FK → goals
- `task_id` UUID FK → tasks
- `agent_id` UUID FK → agents
- `session_id` UUID FK → sessions
- `metric` ENUM (accuracy, relevance, completeness, coherence, efficiency, quality)
- `score` FLOAT
- `threshold` FLOAT
- `passed` BOOLEAN
- `details` TEXT NULLABLE
- `feedback` TEXT NULLABLE

### sessions
- `id` UUID PRIMARY KEY
- `user_id` UUID FK → users
- `goal_id` UUID FK → goals
- `status` ENUM (active, paused, completed, expired)
- `context` JSON NULLABLE
- `summary` TEXT NULLABLE
- `message_count` INTEGER

### log_entries
- `id` UUID PRIMARY KEY
- `level` ENUM (debug, info, warning, error, critical)
- `source` ENUM (agent, api, system, tool, memory, workflow)
- `message` TEXT
- `agent_id` VARCHAR(100) NULLABLE
- `trace_id` VARCHAR(100) NULLABLE
- `span_id` VARCHAR(100) NULLABLE
- `duration_ms` INTEGER NULLABLE
- `metadata` JSON NULLABLE
