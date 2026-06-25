# ForgeAI — Autonomous AI Software Engineering Organization

ForgeAI is a production-grade, Clean Architecture software development engine that transforms high-level product ideas into complete, structured engineering blueprints and workflows using a collaborative network of 18 specialized AI agents managed by LangGraph.

---

## 🚀 Key Architectural Pillars

1. **Dynamic Agent Registry**: Dynamically discovers and instantiates agents with dependency-aware decorators (`@register_agent`), eliminating circular dependencies.
2. **Decoupled Event Bus**: Implements a publisher-subscriber coordination system broadcasting state transitions (`TaskCreated`, `ArchitectureApproved`, `ReviewCompleted`, `QACompleted`, `ReleasePrepared`).
3. **Robust Retry Engine**: Intercepts LLM queries to handle rate limits and parsing faults with configurable exponential backoff limits and fallback handlers.
4. **Concurrent Routing Flow**: Executes validation branches in parallel (QA, Documentation, Static Analysis, Release Planning, Git Strategist) using LangGraph channel reducers to prevent concurrent state updates collision.
5. **Organizational Memory Store**: Repository-backed key-value/document schema mapping decisions, ADR histories, timing breakdowns, and failure logs across Postgres, Redis, Vector (Qdrant), and Memory cache.

---

## 🛠 Directory Layout

```
/Users/harsha/Desktop/An Autonomous AI Software Engineering Organization/
├── forgeai/                  # Core Application Namespace
│   ├── agents/               # 18 Specialized Agents Implementations
│   ├── core/                 # App Config, Exceptions, and Logger
│   ├── models/               # Pydantic Schemas representing Plan outputs
│   ├── repositories/         # Postgres, Redis, Vector, Memory Storage Layer
│   ├── services/             # Dynamic Registry, Event Bus, Retry, LLM
│   ├── workflows/            # LangGraph StateGraph Execution Flow
│   ├── cli.py                # Command Line Interface (CLI) Entrypoint
│   └── main.py               # REST API Server Entrypoint (FastAPI)
├── tests/                    # E2E Acceptance, Integration, and Unit tests
├── docs/                     # ADRs, Event Systems, and Memory schemas
├── requirements.txt          # Python Package Dependencies
└── Dockerfile                # Relational Services Container
```

---

## 💻 Command Line Interface (CLI)

Ensure all package requirements are installed before running:
```bash
pip install -r requirements.txt
```

Exposes 8 subcommands for managing tasks:

### 1. `list-agents`
Lists all loaded agent roles and class definitions:
```bash
python3 -m forgeai.cli list-agents
```

### 2. `validate-project`
Sanity checks LLM credentials, agent registry mappings, and storage endpoints connection states:
```bash
python3 -m forgeai.cli validate-project --repo-mode memory
```

### 3. `create-project`
Creates a local project directory structure and seeds standard config files:
```bash
python3 -m forgeai.cli create-project new_app --idea "Build a task scheduler"
```

### 4. `analyze-repo`
Inspects directories structures for frameworks, architectural splits, test gaps, and technical debt:
```bash
python3 -m forgeai.cli analyze-repo --path .
```

### 5. `run-workflow`
Executes E2E LangGraph workflow for an idea, logging event transitions in real-time:
```bash
python3 -m forgeai.cli run-workflow "Build a College Event Management Platform"
```

### 6. `inspect-memory`
Fetches saved decisions, roadmap milestones, and timeline audits for an idea from memory:
```bash
python3 -m forgeai.cli inspect-memory "Build a College Event Management Platform" --category vision
```

### 7. `view-metrics`
Prints execution timing summaries, token sums, and cost metrics for each node:
```bash
python3 -m forgeai.cli view-metrics "Build a College Event Management Platform"
```

### 8. `export-reports`
Generates structured Markdown reports (vision, architecture, backlog) into a local exports directory:
```bash
python3 -m forgeai.cli export-reports "Build a College Event Management Platform" --output-dir exports
```

---

## 🌐 FastAPI REST API Server

For server deployment, execute:
```bash
PYTHONPATH=. uvicorn forgeai.main:app --reload
```

### Endpoints:
- `GET /health`: Health status diagnostics check.
- `POST /api/v1/plan`: Submits a new idea to execute the workflow.
- `GET /api/v1/plan?idea=IDEA`: Resolves a plan from storage.
- `GET /api/v1/logs?idea=IDEA`: Resolves execution agent trace logs.

---

## 🧪 Testing and Quality Checks

Verify that everything compiles cleanly:

```bash
# Ruff linter
python3 -m ruff check .

# MyPy type validator
python3 -m mypy --explicit-package-bases forgeai

# PyTest suite
python3 -m pytest tests/
```
