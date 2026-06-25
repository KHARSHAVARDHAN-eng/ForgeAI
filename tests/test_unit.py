import pytest
from pydantic import ValidationError

from forgeai.core.config import settings
from forgeai.core.exceptions import ForgeAIError, LLMError
from forgeai.models.planning import ProductVision
from forgeai.repositories.memory import MemoryRepository
from forgeai.services.llm import LLMService

def test_config_defaults():
    assert settings.APP_NAME == "ForgeAI"
    assert settings.is_mock_llm is True or settings.LLM_API_KEY != ""

def test_custom_exceptions():
    err = LLMError("LLM failed", details={"code": 500})
    assert isinstance(err, ForgeAIError)
    assert err.message == "LLM failed"
    assert err.details == {"code": 500}

def test_pydantic_validation():
    # Valid ProductVision creation
    pv = ProductVision(
        title="College Event Management Platform",
        vision_statement="A modern portal for events.",
        target_audience=["Students", "Faculty"],
        value_proposition="Convenience",
        success_metrics=["1000 users"]
    )
    assert pv.title == "College Event Management Platform"

    # Missing required field should raise validation error
    with pytest.raises(ValidationError):
        ProductVision(
            title="Short Title"
            # Missing vision_statement, value_proposition, etc.
        )

def test_memory_repository():
    repo = MemoryRepository()
    idea = "Build a CRM"
    
    # Check no plan exists initially
    assert repo.get_plan(idea) is None
    
    # Save a plan
    mock_plan = {"key": "val"}
    repo.save_plan(idea, mock_plan)
    assert repo.get_plan(idea) == mock_plan
    
    # Save and fetch logs
    repo.save_agent_log(idea, "CEO", {"msg": "vision set"})
    repo.save_agent_log(idea, "PM", {"msg": "stories written"})
    
    logs = repo.get_agent_logs(idea)
    assert len(logs) == 2
    assert logs[0]["agent"] == "CEO"
    assert logs[1]["agent"] == "PM"

def test_mock_llm_service():
    service = LLMService(api_key="mock")
    assert service.is_mock is True
    
    # Test CEO mock output
    from forgeai.models.agent_state import CEOOutput
    from forgeai.prompts.templates import CEO_SYSTEM_PROMPT, CEO_USER_PROMPT
    
    ceo_res = service.generate_json(CEO_SYSTEM_PROMPT, CEO_USER_PROMPT.format(idea="Test Idea"), CEOOutput)
    assert isinstance(ceo_res, CEOOutput)
    assert ceo_res.product_vision.title != ""
    assert len(ceo_res.development_roadmap.milestones) > 0

def test_phase2_pydantic_validation():
    from forgeai.models.engineering import BackendPlan
    
    # Verify BackendPlan validation
    bp = BackendPlan(
        backend_implementation_plan="Test plan",
        endpoint_implementation_order=["/api/v1"],
        database_implementation_order=["table"],
        engineering_effort_estimate="10 hours"
    )
    assert bp.engineering_effort_estimate == "10 hours"
    
    # Missing required field raises validation error
    with pytest.raises(ValidationError):
        BackendPlan(endpoint_implementation_order=[])

def test_phase2_mock_llm():
    service = LLMService(api_key="mock")
    
    from forgeai.models.agent_state import BackendOutput, FrontendOutput, QAOutput, ReviewerOutput, DocOutput
    from forgeai.prompts.templates import (
        BACKEND_SYSTEM_PROMPT, BACKEND_USER_PROMPT,
        FRONTEND_SYSTEM_PROMPT, FRONTEND_USER_PROMPT,
        QA_SYSTEM_PROMPT, QA_USER_PROMPT,
        REVIEWER_SYSTEM_PROMPT, REVIEWER_USER_PROMPT,
        DOC_SYSTEM_PROMPT, DOC_USER_PROMPT
    )
    
    # Test Backend mock
    backend_res = service.generate_json(BACKEND_SYSTEM_PROMPT, BACKEND_USER_PROMPT.format(idea="Test", sprint_backlog_json="{}", architecture_json="{}"), BackendOutput)
    assert isinstance(backend_res, BackendOutput)
    assert backend_res.backend_plan.backend_implementation_plan != ""
    
    # Test Frontend mock
    frontend_res = service.generate_json(FRONTEND_SYSTEM_PROMPT, FRONTEND_USER_PROMPT.format(idea="Test", pm_requirements_json="{}", architecture_json="{}"), FrontendOutput)
    assert isinstance(frontend_res, FrontendOutput)
    assert frontend_res.frontend_plan.frontend_implementation_strategy != ""

    # Test QA mock
    qa_res = service.generate_json(QA_SYSTEM_PROMPT, QA_USER_PROMPT.format(idea="Test", pm_requirements_json="{}", api_proposal_json="{}"), QAOutput)
    assert isinstance(qa_res, QAOutput)
    assert qa_res.qa_plan.test_strategy != ""

    # Test Reviewer mock
    rev_res = service.generate_json(REVIEWER_SYSTEM_PROMPT, REVIEWER_USER_PROMPT.format(idea="Test", backend_plan_json="{}", frontend_plan_json="{}"), ReviewerOutput)
    assert isinstance(rev_res, ReviewerOutput)
    assert len(rev_res.review_report.scalability_concerns) > 0

    # Test Doc mock
    doc_res = service.generate_json(DOC_SYSTEM_PROMPT, DOC_USER_PROMPT.format(idea="Test", tech_stack_json="{}"), DocOutput)
    assert isinstance(doc_res, DocOutput)
    assert doc_res.documentation_plan.api_documentation_plan != ""

def test_phase3_pydantic_validation():
    from forgeai.models.engineering import BackendDeveloperPlan
    
    bd = BackendDeveloperPlan(
        implementation_tasks=["task1"],
        implementation_order=["order1"],
        project_structure="src/",
        api_roadmap=["roadmap1"]
    )
    assert bd.project_structure == "src/"
    
    with pytest.raises(ValidationError):
        BackendDeveloperPlan(implementation_tasks=[]) # project_structure is required

def test_phase3_mock_llm():
    service = LLMService(api_key="mock")
    
    from forgeai.models.agent_state import BackendDevOutput, FrontendDevOutput, DevOpsOutput, GitStrategyOutput, StaticAnalysisOutput
    from forgeai.prompts.templates import (
        BACKEND_DEV_SYSTEM_PROMPT, BACKEND_DEV_USER_PROMPT,
        FRONTEND_DEV_SYSTEM_PROMPT, FRONTEND_DEV_USER_PROMPT,
        DEVOPS_SYSTEM_PROMPT, DEVOPS_USER_PROMPT,
        GIT_STRATEGIST_SYSTEM_PROMPT, GIT_STRATEGIST_USER_PROMPT,
        STATIC_ANALYSIS_SYSTEM_PROMPT, STATIC_ANALYSIS_USER_PROMPT
    )
    
    # Test Backend Developer mock
    bd_res = service.generate_json(
        BACKEND_DEV_SYSTEM_PROMPT,
        BACKEND_DEV_USER_PROMPT.format(idea="Test", backend_plan_json="{}"),
        BackendDevOutput
    )
    assert isinstance(bd_res, BackendDevOutput)
    assert bd_res.backend_dev_plan.project_structure != ""

    # Test Frontend Developer mock
    fd_res = service.generate_json(
        FRONTEND_DEV_SYSTEM_PROMPT,
        FRONTEND_DEV_USER_PROMPT.format(idea="Test", frontend_plan_json="{}"),
        FrontendDevOutput
    )
    assert isinstance(fd_res, FrontendDevOutput)
    assert len(fd_res.frontend_dev_plan.component_order) > 0

    # Test DevOps mock
    devops_res = service.generate_json(
        DEVOPS_SYSTEM_PROMPT,
        DEVOPS_USER_PROMPT.format(idea="Test", tech_stack_json="{}"),
        DevOpsOutput
    )
    assert isinstance(devops_res, DevOpsOutput)
    assert devops_res.devops_plan.docker_strategy != ""

    # Test Git Strategist mock
    git_res = service.generate_json(
        GIT_STRATEGIST_SYSTEM_PROMPT,
        GIT_STRATEGIST_USER_PROMPT.format(idea="Test", sprint_roadmap_json="{}"),
        GitStrategyOutput
    )
    assert isinstance(git_res, GitStrategyOutput)
    assert git_res.git_strategy_plan.branching_strategy != ""

    # Test Static Analysis mock
    sa_res = service.generate_json(
        STATIC_ANALYSIS_SYSTEM_PROMPT,
        STATIC_ANALYSIS_USER_PROMPT.format(idea="Test", tech_stack_json="{}"),
        StaticAnalysisOutput
    )
    assert isinstance(sa_res, StaticAnalysisOutput)
    assert sa_res.static_analysis_plan.ruff_plan != ""

def test_org_memory_and_execution_metrics():
    repo = MemoryRepository()
    idea = "Build a CRM"
    
    # Org Decisions
    assert len(repo.get_org_decisions(idea, "vision")) == 0
    decision = {"vision_statement": "To dominate the CRM market"}
    repo.save_org_decision(idea, "vision", decision)
    decisions = repo.get_org_decisions(idea, "vision")
    assert len(decisions) == 1
    assert decisions[0] == decision
    
    # Execution Metrics
    assert len(repo.get_execution_metrics(idea)) == 0
    metric = {"agent": "CEO", "duration": 0.45, "prompt_tokens": 120, "completion_tokens": 200, "estimated_api_cost": 0.002}
    repo.save_execution_metric(idea, metric)
    metrics = repo.get_execution_metrics(idea)
    assert len(metrics) == 1
    assert metrics[0] == metric


def test_retry_engine():
    from forgeai.services.retry import RetryEngine
    
    engine = RetryEngine(max_retries=2, initial_backoff=0.01)
    
    # 1. Test success on first try
    calls = []
    def success_func():
        calls.append(1)
        return "ok"
    
    res = engine.execute_with_retry(success_func)
    assert res == "ok"
    assert len(calls) == 1

    # 2. Test success after failure
    calls = []
    def retry_success_func():
        calls.append(1)
        if len(calls) < 2:
            raise ValueError("First call failed")
        return "success"
    
    res = engine.execute_with_retry(retry_success_func)
    assert res == "success"
    assert len(calls) == 2

    # 3. Test failure limit exceeded and fallback hook
    calls = []
    def permanent_fail():
        calls.append(1)
        raise ValueError("Always fails")
    
    fallback_called = []
    def fallback_hook():
        fallback_called.append(1)
        return "fallback_val"

    res = engine.execute_with_retry(permanent_fail, fallback_func=fallback_hook)
    assert res == "fallback_val"
    assert len(calls) == 3  # Initial + 2 retries
    assert len(fallback_called) == 1


def test_agent_registry():
    from forgeai.services.registry import register_agent, _global_registry
    from forgeai.agents.base import BaseAgent
    
    @register_agent("Mock Test Agent", dependencies=["Dep1"])
    class MockTestAgent(BaseAgent):
        def run(self, state):
            return {"msg": "mock runs"}

    # Verify discovery
    assert "Mock Test Agent" in _global_registry.discover_agents()
    assert _global_registry.get_dependencies("Mock Test Agent") == ["Dep1"]
    
    # Verify instantiating class
    agent_class = _global_registry.get_agent_class("Mock Test Agent")
    assert agent_class == MockTestAgent


def test_event_bus():
    from forgeai.services.event_bus import EventBus
    
    bus = EventBus()
    received_data = []
    
    def on_custom_event(data):
        received_data.append(data)
        
    bus.subscribe("CustomEvent", on_custom_event)
    bus.publish("CustomEvent", {"payload": "hello"})
    
    assert len(received_data) == 1
    assert received_data[0] == {"payload": "hello"}


def test_human_approval_gate():
    from forgeai.workflows.execution_flow import _check_human_approval, GraphState
    from forgeai.services.di import container
    from forgeai.core.exceptions import WorkflowError
    
    # Save original settings
    orig_require = container.settings.REQUIRE_APPROVALS
    orig_auto = container.settings.AUTO_APPROVE
    
    try:
        container.settings.REQUIRE_APPROVALS = True
        container.settings.AUTO_APPROVE = False
        
        # Test approval not granted raises WorkflowError
        state: GraphState = {
            "idea": "test",
            "approval_signals": {}
        }
        with pytest.raises(WorkflowError):
            _check_human_approval(state, "Sprint Gate", "sprint_approved")
            
        # Test auto-approve grants approval
        container.settings.AUTO_APPROVE = True
        _check_human_approval(state, "Sprint Gate", "sprint_approved")
        assert state["approval_signals"]["sprint_approved"] is True
        
    finally:
        container.settings.REQUIRE_APPROVALS = orig_require
        container.settings.AUTO_APPROVE = orig_auto

