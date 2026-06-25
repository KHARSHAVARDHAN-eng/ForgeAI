import logging
from typing import Optional

from forgeai.core.config import settings
from forgeai.services.llm import LLMService

logger = logging.getLogger(__name__)

class DIContainer:
    _instance: Optional["DIContainer"] = None

    def __init__(self):
        self.settings = settings
        logger.info("Initializing DI Container...")
        
        # Core Services
        self.llm_service = LLMService(
            api_key=settings.LLM_API_KEY,
            api_base=settings.LLM_API_BASE,
            model=settings.LLM_MODEL
        )
        
        # Phase 4 Core Infrastructure
        from forgeai.services.registry import _global_registry
        from forgeai.services.event_bus import EventBus
        from forgeai.services.retry import RetryEngine
        
        self.registry = _global_registry
        self.event_bus = EventBus()
        self.retry_engine = RetryEngine(
            max_retries=settings.RETRY_LIMIT,
            initial_backoff=settings.RETRY_BACKOFF
        )
        
        # Repositories (will be lazily loaded to handle mock/live switches)
        self._postgres_repo = None
        self._redis_repo = None
        self._vector_repo = None
        self._memory_repo = None
        
        # Agents (lazily loaded)
        self._ceo_agent = None
        self._pm_agent = None
        self._architect_agent = None
        self._planner_agent = None
        self._backend_agent = None
        self._frontend_agent = None
        self._qa_agent = None
        self._reviewer_agent = None
        self._doc_agent = None
        self._backend_dev_agent = None
        self._frontend_dev_agent = None
        self._devops_agent = None
        self._git_strategist_agent = None
        self._static_analysis_agent = None
        
        # Phase 4 Agents
        self._repo_analyzer_agent = None
        self._code_gen_coordinator_agent = None
        self._test_execution_agent = None
        self._release_planning_agent = None

    @classmethod
    def get_instance(cls) -> "DIContainer":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    @classmethod
    def reset(cls) -> None:
        """Resets the singleton instance, useful for tests."""
        cls._instance = None

    # --- Repositories ---

    @property
    def memory_repository(self):
        if self._memory_repo is None:
            from forgeai.repositories.memory import MemoryRepository
            self._memory_repo = MemoryRepository()
            logger.info("Initialized In-Memory Repository")
        return self._memory_repo

    @property
    def postgres_repository(self):
        if self._postgres_repo is None:
            from forgeai.repositories.postgres import PostgresRepository
            self._postgres_repo = PostgresRepository(
                db_url=self.settings.postgres_url
            )
            logger.info("Initialized PostgreSQL Repository")
        return self._postgres_repo

    @property
    def redis_repository(self):
        if self._redis_repo is None:
            from forgeai.repositories.redis import RedisRepository
            self._redis_repo = RedisRepository(
                host=self.settings.REDIS_HOST,
                port=self.settings.REDIS_PORT
            )
            logger.info("Initialized Redis Repository")
        return self._redis_repo

    @property
    def vector_repository(self):
        if self._vector_repo is None:
            from forgeai.repositories.vector import QdrantRepository
            self._vector_repo = QdrantRepository(
                host=self.settings.QDRANT_HOST,
                port=self.settings.QDRANT_PORT,
                api_key=self.settings.QDRANT_API_KEY
            )
            logger.info("Initialized Qdrant/Vector Repository")
        return self._vector_repo

    def get_active_repository(self, mode: str = "memory"):
        """
        Dynamically returns the repository depending on mode or application config.
        """
        if mode == "postgres":
            return self.postgres_repository
        elif mode == "redis":
            return self.redis_repository
        elif mode == "vector":
            return self.vector_repository
        return self.memory_repository

    # --- Agents ---

    @property
    def ceo_agent(self):
        if self._ceo_agent is None:
            self._ceo_agent = self.registry.create_agent("CEO", self.llm_service)
            logger.info("Initialized CEO Agent via Registry")
        return self._ceo_agent

    @property
    def pm_agent(self):
        if self._pm_agent is None:
            self._pm_agent = self.registry.create_agent("Product Manager", self.llm_service)
            logger.info("Initialized Product Manager Agent via Registry")
        return self._pm_agent

    @property
    def architect_agent(self):
        if self._architect_agent is None:
            self._architect_agent = self.registry.create_agent("Software Architect", self.llm_service)
            logger.info("Initialized Software Architect Agent via Registry")
        return self._architect_agent

    @property
    def planner_agent(self):
        if self._planner_agent is None:
            self._planner_agent = self.registry.create_agent("Task Planner", self.llm_service)
            logger.info("Initialized Task Planner Agent via Registry")
        return self._planner_agent

    @property
    def backend_agent(self):
        if self._backend_agent is None:
            self._backend_agent = self.registry.create_agent("Backend Engineer", self.llm_service)
            logger.info("Initialized Backend Engineer Agent via Registry")
        return self._backend_agent

    @property
    def frontend_agent(self):
        if self._frontend_agent is None:
            self._frontend_agent = self.registry.create_agent("Frontend Engineer", self.llm_service)
            logger.info("Initialized Frontend Engineer Agent via Registry")
        return self._frontend_agent

    @property
    def qa_agent(self):
        if self._qa_agent is None:
            self._qa_agent = self.registry.create_agent("QA Engineer", self.llm_service)
            logger.info("Initialized QA Engineer Agent via Registry")
        return self._qa_agent

    @property
    def reviewer_agent(self):
        if self._reviewer_agent is None:
            self._reviewer_agent = self.registry.create_agent("Code Reviewer", self.llm_service)
            logger.info("Initialized Code Review Agent via Registry")
        return self._reviewer_agent

    @property
    def doc_agent(self):
        if self._doc_agent is None:
            self._doc_agent = self.registry.create_agent("Documentation Agent", self.llm_service)
            logger.info("Initialized Documentation Agent via Registry")
        return self._doc_agent

    @property
    def backend_dev_agent(self):
        if self._backend_dev_agent is None:
            self._backend_dev_agent = self.registry.create_agent("Backend Developer", self.llm_service)
            logger.info("Initialized Backend Developer Agent via Registry")
        return self._backend_dev_agent

    @property
    def frontend_dev_agent(self):
        if self._frontend_dev_agent is None:
            self._frontend_dev_agent = self.registry.create_agent("Frontend Developer", self.llm_service)
            logger.info("Initialized Frontend Developer Agent via Registry")
        return self._frontend_dev_agent

    @property
    def devops_agent(self):
        if self._devops_agent is None:
            self._devops_agent = self.registry.create_agent("DevOps Planner", self.llm_service)
            logger.info("Initialized DevOps Planner Agent via Registry")
        return self._devops_agent

    @property
    def git_strategist_agent(self):
        if self._git_strategist_agent is None:
            self._git_strategist_agent = self.registry.create_agent("Git Strategist", self.llm_service)
            logger.info("Initialized Git Strategist Agent via Registry")
        return self._git_strategist_agent

    @property
    def static_analysis_agent(self):
        if self._static_analysis_agent is None:
            self._static_analysis_agent = self.registry.create_agent("Static Analysis", self.llm_service)
            logger.info("Initialized Static Analysis Agent via Registry")
        return self._static_analysis_agent

    # --- Phase 4 Agent Properties ---

    @property
    def repo_analyzer_agent(self):
        if self._repo_analyzer_agent is None:
            self._repo_analyzer_agent = self.registry.create_agent("Repository Analyzer", self.llm_service)
            logger.info("Initialized Repository Analyzer Agent via Registry")
        return self._repo_analyzer_agent

    @property
    def code_gen_coordinator_agent(self):
        if self._code_gen_coordinator_agent is None:
            self._code_gen_coordinator_agent = self.registry.create_agent("Code Generation Coordinator", self.llm_service)
            logger.info("Initialized Code Generation Coordinator Agent via Registry")
        return self._code_gen_coordinator_agent

    @property
    def test_execution_agent(self):
        if self._test_execution_agent is None:
            self._test_execution_agent = self.registry.create_agent("Test Execution", self.llm_service)
            logger.info("Initialized Test Execution Agent via Registry")
        return self._test_execution_agent

    @property
    def release_planning_agent(self):
        if self._release_planning_agent is None:
            self._release_planning_agent = self.registry.create_agent("Release Planning", self.llm_service)
            logger.info("Initialized Release Planning Agent via Registry")
        return self._release_planning_agent

# Direct lookup instance
container = DIContainer.get_instance()
