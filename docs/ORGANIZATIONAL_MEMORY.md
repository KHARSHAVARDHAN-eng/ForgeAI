# Organizational Memory & Decisions System

ForgeAI features a robust database-backed **Organizational Memory** to track projects timelines, architectural decision records (ADRs), sprint logs, failure histories, and performance metrics.

---

## 1. Abstract Repositories Extensions

`SharedMemoryRepository` interface defines general key-value/document storage for organizational records:

- `save_org_record(idea, record_type, data)`: Appends an organizational artifact or timeline record under a specific category.
- `get_org_records(idea, record_type)`: Retrieves all historical records under that category.

Concrete implementations:
- `MemoryRepository` (In-memory dict-based list appending)
- `PostgresRepository` (Stores JSON-serialized records in `org_records` table)
- `RedisRepository` (Stores records under Redis List keys `org:{idea}:{record_type}`)
- `QdrantRepository` (Stores records embedded as vector points with metadata fields)

---

## 2. Shared Memory Categories

The following categories of organizational records are captured:

| category | emitter node | content description |
|---|---|---|
| `project_memory` | `CEO` | Stores the overall product vision, value propositions, and success metrics. |
| `sprint_history` | `PM` | Stores the sprint backlog planning iterations and epic alignments. |
| `adr` | `Software Architect` | Stores architectural proposals, chosen patterns, and tech stack details. |
| `tech_debt` | `Code Reviewer` | Tracks structural violations, SOLID errors, and clean architecture leaks. |
| `workflow_timeline` | Node wrapper | Tracks timing metrics, start, end, and duration logs for every single node run. |
| `failure_history` | Node wrapper | Logs execution failures, exceptions, and traceback strings. |
| `execution_history` | Workflow | Captures final summary logs containing total duration, prompt/completion tokens, and api costs. |

---

## 3. Querying Organizational Memory

To fetch decisions or history for a given project idea:

```python
from forgeai.services.di import container

repo = container.get_active_repository(mode="postgres")
idea = "Build a College Event Platform"

# Retrieve all ADRs
adrs = repo.get_org_records(idea, "adr")
for adr in adrs:
    print(f"Decision: {adr['decision']}")
    print(f"Tech Stack: {adr['tech_stack']}")
```
