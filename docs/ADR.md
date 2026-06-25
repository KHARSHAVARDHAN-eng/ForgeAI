# Architectural Decision Record (ADR)

## 1. Dynamic Agent Registry & decorator `@register_agent`

### Context
In previous phases, agents were instantiated explicitly by referencing class imports in `forgeai/services/di.py`. As the number of agents grows (now 18 agents in Phase 4), this manual method leads to circular import risks, boilerplate overhead, and poor maintainability. We need a way to auto-discover and instantiate agents dynamically.

### Decision
Implement a dynamic `AgentRegistry` and a `@register_agent` decorator:
- All agent classes are decorated with `@register_agent(name, dependencies)`.
- At startup, the agent registry auto-registers classes.
- The DI Container (`forgeai/services/di.py`) resolves agents dynamically using `registry.create_agent(name, llm_service)`.

### Consequences
- **Pros**: Reduced dependency boilerplate, easier to add new agents, avoids circular import warnings.
- **Cons**: Dynamic resolution error is deferred to runtime (e.g. key errors if name is typo'd in lookup). This is mitigated by unit tests mapping DI resolution.

---

## 2. Event Bus coordination pattern

### Context
We want agents and workflows to communicate asynchronously or broadcast system-wide updates (e.g., when a blueprint/proposal is finished, a test plan is compiled, or an ADR is created). This enables modular event logging, notifications, and future expansion (e.g. slack alerts or external webhooks).

### Decision
Implement a simple Pub-Sub `EventBus` (`forgeai/services/event_bus.py`):
- Broadcasts transition events: `TaskCreated`, `ArchitectureApproved`, `ReviewCompleted`, `QACompleted`, and `ReleasePrepared`.
- Key node executors register listeners and log events cleanly.

### Consequences
- **Pros**: Uncouples agents from logging/notifier logic.
- **Cons**: Adds asynchronous tracking overhead.

---

## 3. Retry Engine with Exponential Backoff

### Context
Large language model (LLM) API calls are prone to transient rate limits, token budget depletion, or structural schema parse failures. We need a unified retry engine to handle exponential backoff, fallbacks, and hooks.

### Decision
Implement a standalone `RetryEngine` (`forgeai/services/retry.py`):
- Supports exponential backoff (e.g. `sleep_time = backoff * (backoff_factor ** attempt)`).
- Intercepts LLM calls in `generate_json` of `LLMService`.
- Supports alternative model fallback hooks (switching models if primary fails) and custom callback hooks.

### Consequences
- **Pros**: Increased robustness of workflows.
- **Cons**: Transient errors are hidden unless logging levels are set to trace/debug.

---

## 4. Parallel Branching in LangGraph

### Context
Phase 4 introduces concurrent validation checks (QA, Doc, Static Analysis, Release Planning) which do not depend on each other. Running them sequentially increases latency.

### Decision
Leverage LangGraph's native parallel routing support (fan-out and fan-in) to branch execution concurrently at the `Code Reviewer` node, run four validation tracks in parallel, and join back at the `DevOps Planner` node. State variables (`current_agent` and `logs`) are annotated with custom merge reducers to avoid concurrency update conflicts.

### Consequences
- **Pros**: Significant performance improvement in workflow execution duration.
- **Cons**: Requires custom StateGraph channel reducers to avoid `InvalidUpdateError`.
