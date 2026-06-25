import logging
import pkgutil
import importlib
from typing import Dict, Type, List, Optional
from forgeai.agents.base import BaseAgent
from forgeai.services.llm import LLMService
import forgeai.agents

logger = logging.getLogger(__name__)

class AgentRegistry:
    def __init__(self):
        self._agents: Dict[str, Type[BaseAgent]] = {}
        self._dependencies: Dict[str, List[str]] = {}

    def _discover_and_load(self) -> None:
        package = forgeai.agents
        if hasattr(package, "__path__"):
            for _, module_name, _ in pkgutil.iter_modules(package.__path__, package.__name__ + "."):
                try:
                    importlib.import_module(module_name)
                except Exception as e:
                    logger.error("Failed to dynamically load agent module %s: %s", module_name, str(e))

    def register(self, name: str, agent_class: Type[BaseAgent], dependencies: Optional[List[str]] = None) -> None:
        self._agents[name] = agent_class
        self._dependencies[name] = dependencies or []
        logger.info("AgentRegistry: Registered agent '%s' (%s) with dependencies %s", name, agent_class.__name__, self._dependencies[name])

    def get_agent_class(self, name: str) -> Type[BaseAgent]:
        if name not in self._agents:
            raise ValueError(f"Agent '{name}' not found in registry")
        return self._agents[name]

    def create_agent(self, name: str, llm_service: LLMService) -> BaseAgent:
        agent_class = self.get_agent_class(name)
        return agent_class(llm_service=llm_service)

    def discover_agents(self) -> List[str]:
        return list(self._agents.keys())

    def get_dependencies(self, name: str) -> List[str]:
        return self._dependencies.get(name, [])

def register_agent(name: str, dependencies: Optional[List[str]] = None):
    def decorator(cls: Type[BaseAgent]):
        _global_registry.register(name, cls, dependencies)
        return cls
    return decorator

# Global registry instance
_global_registry = AgentRegistry()
_global_registry._discover_and_load()
