import json
import logging
from typing import Optional, List, Dict, Any
import redis

from forgeai.repositories.base import SharedMemoryRepository
from forgeai.core.exceptions import RepositoryError

logger = logging.getLogger(__name__)

class RedisRepository(SharedMemoryRepository):
    def __init__(self, host: str, port: int):
        self.host = host
        self.port = port
        self._client = None

    @property
    def client(self):
        if self._client is None:
            try:
                self._client = redis.Redis(
                    host=self.host,
                    port=self.port,
                    decode_responses=True,
                    socket_timeout=2.0
                )
            except Exception as e:
                logger.error("Failed to construct Redis client: %s", str(e))
                raise RepositoryError(f"Redis initialization failed: {str(e)}") from e
        return self._client

    def save_plan(self, idea: str, plan_data: Dict[str, Any]) -> None:
        key = f"plan:{idea.strip().lower()}"
        try:
            self.client.set(key, json.dumps(plan_data))
            logger.info("Plan cached in Redis for key: %s", key)
        except Exception as e:
            logger.error("Redis set error: %s", str(e))
            raise RepositoryError(f"Redis set failed: {str(e)}") from e

    def get_plan(self, idea: str) -> Optional[Dict[str, Any]]:
        key = f"plan:{idea.strip().lower()}"
        try:
            val = self.client.get(key)
            return json.loads(val) if val else None
        except Exception as e:
            logger.error("Redis get error: %s", str(e))
            raise RepositoryError(f"Redis get failed: {str(e)}") from e

    def save_agent_log(self, idea: str, agent: str, logs: Dict[str, Any]) -> None:
        key = f"logs:{idea.strip().lower()}"
        payload = json.dumps({
            "agent": agent,
            "data": logs
        })
        try:
            self.client.rpush(key, payload)
        except Exception as e:
            logger.error("Redis rpush error: %s", str(e))
            raise RepositoryError(f"Redis rpush failed: {str(e)}") from e

    def get_agent_logs(self, idea: str) -> List[Dict[str, Any]]:
        key = f"logs:{idea.strip().lower()}"
        try:
            items = self.client.lrange(key, 0, -1)
            return [json.loads(item) for item in items]
        except Exception as e:
            logger.error("Redis lrange error: %s", str(e))
            raise RepositoryError(f"Redis lrange failed: {str(e)}") from e

    # --- Phase 3 Additions ---

    def save_org_decision(self, idea: str, category: str, decision: Dict[str, Any]) -> None:
        key = f"decisions:{idea.strip().lower()}:{category.strip().lower()}"
        try:
            self.client.rpush(key, json.dumps(decision))
        except Exception as e:
            logger.error("Redis decisions rpush error: %s", str(e))
            raise RepositoryError(f"Redis save_org_decision failed: {str(e)}") from e

    def get_org_decisions(self, idea: str, category: str) -> List[Dict[str, Any]]:
        key = f"decisions:{idea.strip().lower()}:{category.strip().lower()}"
        try:
            items = self.client.lrange(key, 0, -1)
            return [json.loads(item) for item in items]
        except Exception as e:
            logger.error("Redis decisions lrange error: %s", str(e))
            raise RepositoryError(f"Redis get_org_decisions failed: {str(e)}") from e

    def save_execution_metric(self, idea: str, metrics: Dict[str, Any]) -> None:
        key = f"metrics:{idea.strip().lower()}"
        try:
            self.client.rpush(key, json.dumps(metrics))
        except Exception as e:
            logger.error("Redis metrics rpush error: %s", str(e))
            raise RepositoryError(f"Redis save_execution_metric failed: {str(e)}") from e

    def get_execution_metrics(self, idea: str) -> List[Dict[str, Any]]:
        key = f"metrics:{idea.strip().lower()}"
        try:
            items = self.client.lrange(key, 0, -1)
            return [json.loads(item) for item in items]
        except Exception as e:
            logger.error("Redis metrics lrange error: %s", str(e))
            raise RepositoryError(f"Redis get_execution_metrics failed: {str(e)}") from e

    # --- Phase 4 Implementations ---

    def save_org_record(self, idea: str, record_type: str, data: Dict[str, Any]) -> None:
        key = f"records:{idea.strip().lower()}:{record_type.strip().lower()}"
        try:
            self.client.rpush(key, json.dumps(data))
        except Exception as e:
            logger.error("Redis records rpush error: %s", str(e))
            raise RepositoryError(f"Redis save_org_record failed: {str(e)}") from e

    def get_org_records(self, idea: str, record_type: str) -> List[Dict[str, Any]]:
        key = f"records:{idea.strip().lower()}:{record_type.strip().lower()}"
        try:
            items = self.client.lrange(key, 0, -1)
            return [json.loads(item) for item in items]
        except Exception as e:
            logger.error("Redis records lrange error: %s", str(e))
            raise RepositoryError(f"Redis get_org_records failed: {str(e)}") from e
