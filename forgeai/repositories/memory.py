import os
import json
from typing import Optional, List, Dict, Any
from forgeai.repositories.base import SharedMemoryRepository

class MemoryRepository(SharedMemoryRepository):
    def __init__(self):
        self._cache_file = ".forgeai_cache.json"
        self._plans: Dict[str, Dict[str, Any]] = {}
        self._logs: Dict[str, List[Dict[str, Any]]] = {}
        self._decisions: Dict[str, Dict[str, List[Dict[str, Any]]]] = {}
        self._metrics: Dict[str, List[Dict[str, Any]]] = {}
        self._records: Dict[str, Dict[str, List[Dict[str, Any]]]] = {}
        self._load_cache()

    def _load_cache(self) -> None:
        if os.path.exists(self._cache_file):
            try:
                with open(self._cache_file, "r") as f:
                    data = json.load(f)
                    self._plans = data.get("plans", {})
                    self._logs = data.get("logs", {})
                    self._decisions = data.get("decisions", {})
                    self._metrics = data.get("metrics", {})
                    self._records = data.get("records", {})
            except Exception:
                pass

    def _save_cache(self) -> None:
        try:
            with open(self._cache_file, "w") as f:
                json.dump({
                    "plans": self._plans,
                    "logs": self._logs,
                    "decisions": self._decisions,
                    "metrics": self._metrics,
                    "records": self._records
                }, f, indent=2)
        except Exception:
            pass

    def save_plan(self, idea: str, plan_data: Dict[str, Any]) -> None:
        self._plans[idea.strip().lower()] = plan_data
        self._save_cache()

    def get_plan(self, idea: str) -> Optional[Dict[str, Any]]:
        return self._plans.get(idea.strip().lower())

    def save_agent_log(self, idea: str, agent: str, logs: Dict[str, Any]) -> None:
        key = idea.strip().lower()
        if key not in self._logs:
            self._logs[key] = []
        self._logs[key].append({
            "agent": agent,
            "data": logs
        })
        self._save_cache()

    def get_agent_logs(self, idea: str) -> List[Dict[str, Any]]:
        return self._logs.get(idea.strip().lower(), [])

    # --- Phase 3 Implementations ---

    def save_org_decision(self, idea: str, category: str, decision: Dict[str, Any]) -> None:
        key = idea.strip().lower()
        cat_key = category.strip().lower()
        if key not in self._decisions:
            self._decisions[key] = {}
        if cat_key not in self._decisions[key]:
            self._decisions[key][cat_key] = []
        self._decisions[key][cat_key].append(decision)
        self._save_cache()

    def get_org_decisions(self, idea: str, category: str) -> List[Dict[str, Any]]:
        key = idea.strip().lower()
        cat_key = category.strip().lower()
        return self._decisions.get(key, {}).get(cat_key, [])

    def save_execution_metric(self, idea: str, metrics: Dict[str, Any]) -> None:
        key = idea.strip().lower()
        if key not in self._metrics:
            self._metrics[key] = []
        self._metrics[key].append(metrics)
        self._save_cache()

    def get_execution_metrics(self, idea: str) -> List[Dict[str, Any]]:
        return self._metrics.get(idea.strip().lower(), [])

    # --- Phase 4 Implementations ---

    def save_org_record(self, idea: str, record_type: str, data: Dict[str, Any]) -> None:
        key = idea.strip().lower()
        rec_key = record_type.strip().lower()
        if key not in self._records:
            self._records[key] = {}
        if rec_key not in self._records[key]:
            self._records[key][rec_key] = []
        self._records[key][rec_key].append(data)
        self._save_cache()

    def get_org_records(self, idea: str, record_type: str) -> List[Dict[str, Any]]:
        key = idea.strip().lower()
        rec_key = record_type.strip().lower()
        return self._records.get(key, {}).get(rec_key, [])
