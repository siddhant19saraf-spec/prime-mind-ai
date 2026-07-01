# PrimeMind AI — Architecture Diagrams

This directory contains architecture diagrams for the PrimeMind AI platform.

## System Architecture

```mermaid
graph TB
    subgraph Frontend["Frontend (Next.js 15)"]
        Pages["14 Routes<br/>Landing, Auth, Dashboard,<br/>Goals, Tasks, Workforce,<br/>Reports, Analytics, Knowledge,<br/>Memory, Evaluation, Settings, Demo"]
        UI["UI Components<br/>Radix UI, Tailwind, Recharts"]
    end

    subgraph Backend["Backend (FastAPI)"]
        API["REST API<br/>12 Route Modules"]
        Auth["Auth Layer<br/>JWT / bcrypt"]
        
        subgraph Agents["Agent System"]
            MB["Message Bus<br/>Pub/Sub"]
            EX["Executive Agent"]
            PL["Planner Agent"]
            RS["Research Agent"]
            FI["Finance Agent"]
            OP["Operations Agent"]
            EV["Evaluation Agent"]
            RP["Reporting Agent"]
            ME["Memory Agent"]
            CE["Consensus Engine"]
        end
        
        subgraph Data["Data Layer"]
            ORM["SQLAlchemy 2.0<br/>Async ORM"]
            MS["Memory Store<br/>7 Types"]
        end
        
        OBS["Observability<br/>Logs, Metrics, Bus"]
    end

    subgraph External["External"]
        LLM["Gemini / Google ADK"]
        DB[("PostgreSQL<br/>SQLite fallback")]
    end

    Frontend -- HTTP/JSON --> API
    MB <--> EX & PL & RS & FI & OP & EV & RP & ME
    CE <--> MB
    API --> Auth
    API --> Agents
    API --> OBS
    Agents --> ORM
    ORM --> DB
    Agents -.-> LLM
```

## Agent Workflow

```mermaid
sequenceDiagram
    participant User
    participant API as REST API
    participant EX as Executive Agent
    participant PL as Planner Agent
    participant RS as Research Agent
    participant OP as Operations Agent
    participant EV as Evaluation Agent
    participant RP as Reporting Agent
    participant MB as Message Bus

    User->>API: Create Goal
    API->>EX: Deploy goal
    EX->>MB: Publish goal_created
    MB->>PL: Subscribe & plan
    PL->>MB: Publish plan_ready
    
    par Execute steps
        MB->>RS: Research task
        RS->>MB: Publish research_complete
        MB->>OP: Operations task
        OP->>MB: Publish operations_complete
    end
    
    MB->>EV: Evaluate results
    EV->>MB: Publish evaluation_complete
    MB->>RP: Generate report
    RP->>MB: Publish report_ready
    MB->>API: Workflow complete
    API->>User: Return results
```

## Database Entity Relationship

```mermaid
erDiagram
    User ||--o{ Organization : "has many"
    User ||--o{ Goal : "creates"
    Organization ||--o{ Project : "has many"
    Organization ||--o{ OrganizationMember : "has members"
    OrganizationMember }|--|| User : "references"
    Project ||--o{ Goal : "has many"
    Goal ||--o{ Task : "contains"
    Goal ||--o{ Memory : "references"
    Goal ||--o{ Report : "generates"
    Agent ||--o{ Task : "assigned to"
    Agent ||--o{ EvaluationResult : "scored by"
    Task ||--o{ Memory : "produces"

    User {
        uuid id PK
        string email UK
        string password_hash
        string name
        datetime created_at
    }
    Organization {
        uuid id PK
        string name
        string slug UK
    }
    Project {
        uuid id PK
        uuid organization_id FK
        string name
        text description
        uuid created_by FK
    }
    Goal {
        uuid id PK
        uuid project_id FK
        uuid owner_id FK
        string title
        text description
        enum status
        float progress
        enum priority
    }
    Task {
        uuid id PK
        uuid goal_id FK
        string title
        enum task_type
        enum status
        string assigned_agent
        int execution_order
        float progress
    }
    Memory {
        uuid id PK
        uuid goal_id FK
        uuid user_id FK
        text content
        enum memory_type
    }
    Agent {
        uuid id PK
        string name
        string agent_type
        enum status
        json config
    }
    EvaluationResult {
        uuid id PK
        uuid agent_id FK
        float score
        text feedback
        json metrics
    }
    Report {
        uuid id PK
        uuid goal_id FK
        string title
        enum report_type
        enum status
        json metrics
    }
```

## Deployment Architecture

```mermaid
graph LR
    subgraph Dev["Development"]
        BDev["Backend<br/>uvicorn :8000"]
        FDev["Frontend<br/>next dev :3000"]
        SQL[("SQLite")]
        BDev --> SQL
    end

    subgraph Docker["Docker (Production-like)"]
        direction TB
        BE["Backend<br/>Container :8000"]
        FE["Frontend<br/>Container :3000"]
        PG[("PostgreSQL<br/>:5432")]
        RD[("Redis<br/>:6379")]
        BE --> PG
        BE --> RD
    end

    subgraph Cloud["Cloud (Future)"]
        GCR["GCP Cloud Run<br/>Backend Service"]
        GCS["GCP Cloud Storage<br/>Frontend Static"]
        CSQL[("Cloud SQL<br/>PostgreSQL")]
        GCR --> CSQL
    end

    User --> FDev
    User --> FE
    FDev --> BDev
    FE --> BE
```

## Authentication Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant API as Backend API
    participant DB as Database

    User->>Frontend: Register (email, password)
    Frontend->>API: POST /auth/register
    API->>API: Hash password (bcrypt)
    API->>DB: Store user
    DB-->>API: User created
    API-->>Frontend: 201 Created

    User->>Frontend: Login
    Frontend->>API: POST /auth/login
    API->>DB: Verify credentials
    DB-->>API: Valid
    API->>API: Generate JWT (access + refresh)
    API-->>Frontend: tokens

    User->>Frontend: Access protected page
    Frontend->>API: GET /goals (Bearer token)
    API->>API: Verify JWT signature
    API->>API: Check expiry
    API-->>Frontend: 200 OK + data
```

## Memory Flow

```mermaid
graph TD
    subgraph Sources["Memory Sources"]
        CONV["Conversation<br/>History"]
        GOAL["Goal Context"]
        TASK["Task Results"]
        AGENT["Agent Insights"]
    end

    subgraph Store["Memory Store"]
        MT["7 Memory Types"]
        INDEX["Vector Index"]
        CACHE["Recent Cache"]
    end

    subgraph Query["Query Patterns"]
        RET["Context Retrieval<br/>by goal_id"]
        SEARCH["Semantic Search<br/>by content"]
        FILTER["Type Filter<br/>by memory_type"]
    end

    subgraph Consumers["Consumers"]
        AG["AI Agents"]
        UI["Frontend UI"]
        RP["Reports"]
    end

    Sources --> MT
    MT --> INDEX
    INDEX --> CACHE
    CACHE --> RET
    CACHE --> SEARCH
    CACHE --> FILTER
    RET --> AG
    RET --> UI
    RET --> RP
    SEARCH --> AG
    FILTER --> UI
```

## Knowledge Graph

```mermaid
graph LR
    E1[("Entity A")]
    E2[("Entity B")]
    E3[("Entity C")]
    E4[("Entity D")]
    
    E1 -->|"relationship_1"| E2
    E1 -->|"relationship_2"| E3
    E2 -->|"relationship_3"| E4
    E3 -->|"relationship_4"| E4
    E3 -.->|"contextual"| E2

    subgraph API_Layer["API Layer"]
        CRUD["CRUD Endpoints"]
        KG_SVC["Knowledge Service"]
    end

    API_Layer --> E1
    API_Layer --> E2
    KG_SVC -->|"traversal"| E3
    KG_SVC -->|"traversal"| E4
```

## Agent Communication Sequence

```mermaid
sequenceDiagram
    participant User
    participant API as /api/v1
    participant EXEC as Executive
    participant PLAN as Planner
    participant RSCH as Research
    participant FIN as Finance
    participant OPS as Operations
    participant EVAL as Evaluation
    participant REPO as Reporting
    participant MEM as Memory

    User->>API: POST /goals (create goal)
    API->>EXEC: goal_created event
    EXEC->>PLAN: Decompose goal
    PLAN->>MEM: Store plan
    PLAN->>EXEC: plan_ready
    
    EXEC->>RSCH: research_request
    EXEC->>FIN: finance_request
    EXEC->>OPS: operations_request
    
    RSCH->>MEM: Store research
    FIN->>MEM: Store finance data
    OPS->>MEM: Store operations plan
    
    RSCH->>EXEC: research_complete
    FIN->>EXEC: finance_complete
    OPS->>EXEC: operations_complete
    
    EXEC->>EVAL: evaluation_request
    EVAL->>EXEC: evaluation_complete
    
    EXEC->>REPO: report_request
    REPO->>MEM: Store report
    REPO->>EXEC: report_ready
    
    EXEC->>API: goal_completed
    API->>User: 200 OK (goal result)
```
