# Agent Registry & Dynamic Discovery

To scale the organization without manually maintaining large instantiation structures or risking circular imports, ForgeAI employs a dynamic class registry.

---

## 1. Registration and `@register_agent` Decorator

Agent classes inherit from `BaseAgent` and use the `@register_agent` decorator to register themselves with their workspace name and optional list of dependencies.

```python
from forgeai.services.registry import register_agent
from forgeai.agents.base import BaseAgent

@register_agent("Repository Analyzer", dependencies=["Developer"])
class RepositoryAnalyzerAgent(BaseAgent):
    def run(self, state):
        # Implementation...
        return {"repository_analyzer_output": {}}
```

This registers the class in `_global_registry` under the name `"Repository Analyzer"`.

---

## 2. Dynamic Discovery

The `AgentRegistry` exposes methods to query what agents have been loaded:

- `discover_agents()`: Returns a list of strings representing the names of all registered agents in the environment.
- `get_dependencies(name)`: Retrieves the list of dependencies for a given agent.
- `get_agent_class(name)`: Returns the class definition of the requested agent, throwing a `ValueError` if the name is not registered.
- `create_agent(name, llm_service)`: Instantiates the agent class with the requested dependencies dynamically.

---

## 3. Integration with Dependency Injection

The DI Container (`forgeai/services/di.py`) initializes agents via the registry:

```python
# Instead of:
# from forgeai.agents.pm import PMAgent
# self._pm_agent = PMAgent(llm_service=self.llm_service)

# We use:
self._pm_agent = self.registry.create_agent("Product Manager", self.llm_service)
```

This decouples the DI Container class list from hardcoded class imports, eliminating circular imports.
