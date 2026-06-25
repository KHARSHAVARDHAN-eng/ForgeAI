from abc import ABC, abstractmethod
from typing import Dict, Any
from forgeai.services.llm import LLMService

class BaseAgent(ABC):
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service

    @abstractmethod
    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executes the agent logic given the current state of the workflow graph.
        Returns the update dictionary to apply to the state.
        """
        pass
