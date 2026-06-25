from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any

class SharedMemoryRepository(ABC):
    @abstractmethod
    def save_plan(self, idea: str, plan_data: Dict[str, Any]) -> None:
        """Saves a generated engineering plan for a given idea."""
        pass

    @abstractmethod
    def get_plan(self, idea: str) -> Optional[Dict[str, Any]]:
        """Retrieves a previously saved engineering plan."""
        pass

    @abstractmethod
    def save_agent_log(self, idea: str, agent: str, logs: Dict[str, Any]) -> None:
        """Appends logs for a specific agent during execution."""
        pass

    @abstractmethod
    def get_agent_logs(self, idea: str) -> List[Dict[str, Any]]:
        """Retrieves execution logs for all agents related to an idea."""
        pass

    # --- Phase 3 Additions ---
    
    @abstractmethod
    def save_org_decision(self, idea: str, category: str, decision: Dict[str, Any]) -> None:
        """Saves an organizational decision (e.g. risks, sprint decisions, tech debt) to memory."""
        pass

    @abstractmethod
    def get_org_decisions(self, idea: str, category: str) -> List[Dict[str, Any]]:
        """Retrieves organizational decisions under a specific category for an idea."""
        pass

    @abstractmethod
    def save_execution_metric(self, idea: str, metrics: Dict[str, Any]) -> None:
        """Saves execution performance metrics (e.g. latency, cost, retry count) for an execution run."""
        pass

    @abstractmethod
    def get_execution_metrics(self, idea: str) -> List[Dict[str, Any]]:
        """Retrieves execution metrics logs for an idea."""
        pass

    # --- Phase 4 Additions ---

    @abstractmethod
    def save_org_record(self, idea: str, record_type: str, data: Dict[str, Any]) -> None:
        """Saves a general organizational record (ADR, failures, timelines, etc.) to memory."""
        pass

    @abstractmethod
    def get_org_records(self, idea: str, record_type: str) -> List[Dict[str, Any]]:
        """Retrieves general organizational records by type for an idea."""
        pass
