# ForgeAI Phase 4 Architecture Document

## Overview
ForgeAI is an Autonomous AI Software Engineering Organization designed to transform high-level software product ideas into a complete, structured engineering and execution plan.

In Phase 4, ForgeAI evolves into an **Autonomous Software Development Organization**, introducing:
- **Dynamic Agent Registry**: An automatic discovery and class loading system utilizing `@register_agent` class decorators.
- **Event Bus System**: A subscriber-publisher coordination pattern broadcasting transitions (`TaskCreated`, `ArchitectureApproved`, `ReviewCompleted`, `QACompleted`, `ReleasePrepared`).
- **Retry Engine**: Exponential backoff, fallback execution, and alternative model hooks to handle LLM transient failures.
- **Parallel Routing**: LangGraph concurrency branching where `QA` -> `Test Execution`, `Documentation`, `Static Analysis`, `Release Planning`, and `Git Strategist` execute in parallel, fanning back into the `DevOps` compiler.
- **Human Approval Gates**: Checkpoint blocks for sprint roadmap, systems architecture, and deployment release stages.

---

## System Architecture (Clean Architecture)

ForgeAI follows strict **Clean Architecture** and SOLID design principles:

```mermaid
graph TD
    subgraph Frameworks & Drivers
        FastAPI[FastAPI Server]
        LangGraph[LangGraph Engine]
        PostgreSQL[PostgreSQL Database]
        Redis[Redis Cache]
        Qdrant[Qdrant Vector DB]
    end

    subgraph Interface Adapters
        Controllers[API Endpoints]
        LLM[LLM Service & MockLLM]
        Repos[DB Repositories]
    end

    subgraph Business Logic / Use Cases
        CEO[CEO Agent]
        PM[Product Manager Agent]
        Arch[Software Architect Agent]
        Plan[Task Planner Agent]
        BE[Backend Engineer Agent]
        FE[Frontend Engineer Agent]
        QA[QA Engineer Agent]
        Rev[Code Reviewer Agent]
        Doc[Documentation Agent]
        BEDev[Backend Developer Agent]
        FEDev[Frontend Developer Agent]
        DevOps[DevOps Planner Agent]
        Git[Git Strategist Agent]
        SA[Static Analysis Agent]
        RepoAna[Repository Analyzer Agent]
        CodeGen[Code Generation Coordinator Agent]
        TestExec[Test Execution Agent]
        RelPlan[Release Planning Agent]
        Workflow[LangGraph Workflow]
    end

    subgraph Domain / Core
        Models[Pydantic Models]
        Config[App Settings]
        Exceptions[Custom Exceptions]
    end

    FastAPI --> Controllers
    Controllers --> Workflow
    Workflow --> CEO & PM & Arch & Plan & BE & FE & BEDev & FEDev & QA & Rev & Doc & Git & SA & DevOps & RepoAna & CodeGen & TestExec & RelPlan
    CEO & PM & Arch & Plan & BE & FE & BEDev & FEDev & QA & Rev & Doc & Git & SA & DevOps & RepoAna & CodeGen & TestExec & RelPlan --> Models
    CEO & PM & Arch & Plan & BE & FE & BEDev & FEDev & QA & Rev & Doc & Git & SA & DevOps & RepoAna & CodeGen & TestExec & RelPlan --> LLM
    Repos --> PostgreSQL & Redis & Qdrant
    Workflow --> Repos
```

### 1. Domain Layer (`forgeai/models/` and `forgeai/core/`)
- **Pydantic Models (`planning.py`, `tech_proposal.py`, `engineering.py`, `agent_state.py`)**: Data contracts, schemas, and wrappers representing the final execution plans (including the 4 new schemas: `RepositoryAnalyzerPlan`, `CodeGenerationCoordinatorPlan`, `TestExecutionPlan`, and `ReleasePlan`).
- **Configuration (`config.py`)**: Centralized application settings containing flags for retries limit, backoff multipliers, and human approval toggles (`REQUIRE_APPROVALS`, `AUTO_APPROVE`).

### 2. Service & Adapter Layer (`forgeai/services/` and `forgeai/repositories/`)
- **LLM Service (`llm.py`)**: Interfaces with LLMs using `RetryEngine` handlers for rate limits, token metrics collection, and latency logs. Includes rich mock handlers for all 18 agent plans.
- **Agent Registry (`registry.py`)**: Dynamic discovery registry resolving dependencies and class bindings.
- **Event Bus (`event_bus.py`)**: Message broker for decoupled, event-driven transitions.
- **Retry Engine (`retry.py`)**: Executes functions with exponential backoff delays, retries, and fallback methods.
- **Shared Memory Repositories (`repositories/`)**:
  - Upgraded base interface `SharedMemoryRepository` supporting `save_org_record` and `get_org_records`.
  - concrete implementations database schemas in Postgres, Redis, Vector (Qdrant), and Memory repos.

### 3. Agent & Workflow Layer (`forgeai/agents/` and `forgeai/workflows/`)
- **Base Agent (`base.py`)**: Common interface.
- **CEO Agent (`ceo.py`)**: Emitters: `TaskCreated` event.
- **Product Manager Agent (`pm.py`)**: Refined backlog with sprint backlog human checkpoint gate.
- **Software Architect Agent (`architect.py`)**: Designs folder structures. Emitters: `ArchitectureApproved` event.
- **Task Planner Agent (`planner.py`)**: Roadmaps and risks assessment.
- **Backend Engineer Agent (`backend.py`)**: Endpoint implementation sequences.
- **Frontend Engineer Agent (`frontend.py`)**: State management and routing plans.
- **Backend Developer Agent (`backend_dev.py`)**: Technical tasks specifications.
- **Frontend Developer Agent (`frontend_dev.py`)**: Components rendering tickets.
- **Repository Analyzer Agent (`repo_analyzer.py`)** [NEW]: Scans structural directories and reports technical debt.
- **Code Generation Coordinator Agent (`code_gen_coord.py`)** [NEW]: Formulates coding sequencing plans.
- **Code Reviewer Agent (`reviewer.py`)**: SOLID validation auditing. Emitters: `ReviewCompleted` event.
- **QA Engineer Agent (`qa.py`)**: Test cases design. Emitters: `QACompleted` event.
- **Test Execution Agent (`test_execution.py`)** [NEW]: Coordinates coverage gates.
- **Documentation Agent (`doc.py`)**: Onboarding guides and reference docs.
- **Git Strategist Agent (`git_strategist.py`)**: Formulates branch models.
- **Static Analysis Agent (`static_analysis.py`)**: Strict typing and Ruff checks.
- **Release Planning Agent (`release_planning.py`)** [NEW]: Release procedures and rollbacks. Emitters: `ReleasePrepared` event. Checkpoint: Deployment gate.
- **DevOps Planner Agent (`devops.py`)**: Orchestrates containerization.
- **LangGraph Workflow (`execution_flow.py`)**: Runs CEO, PM, Architect, Planner, Backend, Frontend, Backend Dev, Frontend Dev, Repo Analyzer, Code Gen Coordinator, and Reviewer in sequence. At Reviewer, fans out to QA (sequenced into Test Execution), Doc, Static Analysis, Release Planning, and Git Strategist in parallel, joining at DevOps Planner prior to Ending.

---

## Data Flows and Transitions

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant API as FastAPI Router
    participant WG as LangGraph Workflow
    participant SEQ as Sequential Agents
    participant PAR as Parallel Branching (QA/Doc/SA/Rel/Git)
    participant MEM as Shared Memory Repos

    User->>API: POST /api/v1/plan (idea)
    API->>WG: run_engineering_workflow(idea)
    
    rect rgb(20, 20, 30)
        note right of WG: Sequential Phase
        WG->>SEQ: Execute planning sequentially (CEO to Reviewer)
        SEQ-->>WG: Return intermediary proposals
        WG->>MEM: Save logs, decisions, and workflow timeline entries
    end

    rect rgb(30, 20, 20)
        note right of WG: Parallel Phase
        WG->>PAR: Fan-out validation (QA->TestExec, Doc, StaticAnalysis, ReleasePlan, GitStrategist)
        PAR-->>WG: Collect parallel updates (merged with StateGraph reducers)
        WG->>MEM: Save validation plans and timeline metrics
    end

    WG->>SEQ: Run DevOps node compiler
    SEQ-->>WG: DevOpsPlan
    WG->>MEM: Save Full Engineering Plan & summary execution history
    WG->>API: Return FullEngineeringPlan
    API->>User: JSON Response
```
