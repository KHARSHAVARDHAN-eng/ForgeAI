import pytest
from forgeai.services.di import container, DIContainer
from forgeai.workflows.execution_flow import compiled_graph
from forgeai.repositories.postgres import PostgresRepository
from forgeai.repositories.redis import RedisRepository
from forgeai.repositories.vector import QdrantRepository
from forgeai.core.exceptions import RepositoryError

def test_dependency_injection_resolution():
    # Reset and test resolving DI container components
    DIContainer.reset()
    new_container = DIContainer.get_instance()
    
    assert new_container.llm_service is not None
    
    # Resolve agents
    assert new_container.ceo_agent is not None
    assert new_container.pm_agent is not None
    assert new_container.architect_agent is not None
    assert new_container.planner_agent is not None
    assert new_container.backend_agent is not None
    assert new_container.frontend_agent is not None
    assert new_container.qa_agent is not None
    assert new_container.reviewer_agent is not None
    assert new_container.doc_agent is not None
    assert new_container.backend_dev_agent is not None
    assert new_container.frontend_dev_agent is not None
    assert new_container.devops_agent is not None
    assert new_container.git_strategist_agent is not None
    assert new_container.static_analysis_agent is not None
    
    # Resolve memory repository
    assert new_container.get_active_repository(mode="memory") is not None

def test_graph_compilation():
    # Verify the compiled graph is built and has nodes/edges
    assert compiled_graph is not None
    # We can inspect internal details or simply verify it exposes the invoke method
    assert hasattr(compiled_graph, "invoke")
    assert hasattr(compiled_graph, "stream")

def test_database_repositories_initialization():
    # Verify we can instantiate repositories with standard parameters without raising errors on init
    pg_repo = PostgresRepository("postgresql://localhost:5432/testdb")
    assert pg_repo.engine is not None
    
    redis_repo = RedisRepository(host="localhost", port=6379)
    assert redis_repo.host == "localhost"
    
    qdrant_repo = QdrantRepository(host="localhost", port=6333)
    assert qdrant_repo.host == "localhost"

def test_repository_connection_error_handling():
    # Verifying that attempting database actions on non-existent hosts correctly raises RepositoryError
    invalid_pg = PostgresRepository("postgresql://non_existent_host_forgeai:5432/dbname")
    with pytest.raises(RepositoryError):
        invalid_pg.save_plan("Test Idea", {"key": "val"})

    invalid_redis = RedisRepository(host="non_existent_host_forgeai", port=6379)
    with pytest.raises(RepositoryError):
        invalid_redis.save_plan("Test Idea", {"key": "val"})

    invalid_qdrant = QdrantRepository(host="non_existent_host_forgeai", port=6333)
    with pytest.raises(RepositoryError):
        invalid_qdrant.save_plan("Test Idea", {"key": "val"})


def test_org_records_integration():
    repo = container.get_active_repository(mode="memory")
    idea = "Build a custom AI CLI"
    
    # Verify initial state
    records = repo.get_org_records(idea, "adr")
    assert len(records) == 0
    
    # Save a record
    adr_entry = {"decision": "Use click framework", "status": "approved"}
    repo.save_org_record(idea, "adr", adr_entry)
    
    # Fetch and verify
    records = repo.get_org_records(idea, "adr")
    assert len(records) == 1
    assert records[0] == adr_entry

