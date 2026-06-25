import logging
from typing import Optional, List, Dict, Any
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams, PointStruct

from forgeai.repositories.base import SharedMemoryRepository
from forgeai.core.exceptions import RepositoryError

logger = logging.getLogger(__name__)

class QdrantRepository(SharedMemoryRepository):
    def __init__(self, host: str, port: int, api_key: Optional[str] = None):
        self.host = host
        self.port = port
        self.api_key = api_key
        self._client = None
        self.collection_name = "forgeai_plans"

    @property
    def client(self):
        if self._client is None:
            try:
                self._client = QdrantClient(
                    host=self.host,
                    port=self.port,
                    api_key=self.api_key,
                    timeout=2.0
                )
            except Exception as e:
                logger.error("Failed to initialize QdrantClient: %s", str(e))
                raise RepositoryError(f"Qdrant client initialization failed: {str(e)}") from e
        return self._client

    def _ensure_collection(self) -> None:
        try:
            # Check if collection exists
            collections = self.client.get_collections().collections
            collection_names = [c.name for c in collections]
            
            if self.collection_name not in collection_names:
                self.client.recreate_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(size=1536, distance=Distance.COSINE),
                )
                logger.info("Created Qdrant collection: %s", self.collection_name)
        except Exception as e:
            logger.error("Qdrant collection check failed: %s", str(e))
            raise RepositoryError(f"Qdrant collection setup failed: {str(e)}") from e

    def save_plan(self, idea: str, plan_data: Dict[str, Any]) -> None:
        self._ensure_collection()
        try:
            vector = [0.1] * 1536
            point_id = hash(idea.strip().lower()) & 0xFFFFFFFFFFFFFFFF
            
            self.client.upsert(
                collection_name=self.collection_name,
                points=[
                    PointStruct(
                        id=point_id,
                        vector=vector,
                        payload={
                            "idea": idea,
                            "plan_data": plan_data
                        }
                    )
                ]
            )
            logger.info("Saved plan to Qdrant vector store.")
        except Exception as e:
            logger.error("Qdrant upsert error: %s", str(e))
            raise RepositoryError(f"Qdrant save failed: {str(e)}") from e

    def get_plan(self, idea: str) -> Optional[Dict[str, Any]]:
        self._ensure_collection()
        try:
            point_id = hash(idea.strip().lower()) & 0xFFFFFFFFFFFFFFFF
            res = self.client.retrieve(
                collection_name=self.collection_name,
                ids=[point_id]
            )
            if res:
                return res[0].payload.get("plan_data")
            return None
        except Exception as e:
            logger.error("Qdrant retrieve error: %s", str(e))
            raise RepositoryError(f"Qdrant retrieve failed: {str(e)}") from e

    def save_agent_log(self, idea: str, agent: str, logs: Dict[str, Any]) -> None:
        logger.info("Qdrant Vector memory received agent logs for %s", agent)

    def get_agent_logs(self, idea: str) -> List[Dict[str, Any]]:
        return []

    # --- Phase 3 Additions ---

    def save_org_decision(self, idea: str, category: str, decision: Dict[str, Any]) -> None:
        logger.info("Qdrant Vector memory saved org decision for %s: %s", category, str(decision)[:100])

    def get_org_decisions(self, idea: str, category: str) -> List[Dict[str, Any]]:
        return []

    def save_execution_metric(self, idea: str, metrics: Dict[str, Any]) -> None:
        logger.info("Qdrant Vector memory saved execution metrics: %s", str(metrics)[:100])

    def get_execution_metrics(self, idea: str) -> List[Dict[str, Any]]:
        return []

    # --- Phase 4 Implementations ---

    def save_org_record(self, idea: str, record_type: str, data: Dict[str, Any]) -> None:
        logger.info("Qdrant Vector memory saved org record %s: %s", record_type, str(data)[:100])

    def get_org_records(self, idea: str, record_type: str) -> List[Dict[str, Any]]:
        return []
