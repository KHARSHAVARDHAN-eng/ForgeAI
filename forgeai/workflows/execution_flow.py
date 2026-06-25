import logging
import time
from typing import Dict, Any, TypedDict, List, Annotated
from langgraph.graph import StateGraph, END

from forgeai.services.di import container
from forgeai.models.agent_state import FullEngineeringPlan
from forgeai.core.exceptions import WorkflowError

logger = logging.getLogger(__name__)

def reduce_current_agent(left: str, right: str) -> str:
    return right

def reduce_logs(left: List[Dict[str, Any]], right: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    merged = list(left) if left else []
    for item in right:
        if item not in merged:
            merged.append(item)
    return merged

# Define the GraphState type mapping to keys in our workflow
class GraphState(TypedDict):
    idea: str
    ceo_output: Dict[str, Any]
    pm_output: Dict[str, Any]
    architect_output: Dict[str, Any]
    planner_output: Dict[str, Any]
    backend_output: Dict[str, Any]
    frontend_output: Dict[str, Any]
    qa_output: Dict[str, Any]
    reviewer_output: Dict[str, Any]
    doc_output: Dict[str, Any]
    backend_dev_output: Dict[str, Any]
    frontend_dev_output: Dict[str, Any]
    devops_output: Dict[str, Any]
    git_strategy_output: Dict[str, Any]
    static_analysis_output: Dict[str, Any]
    
    # Phase 4 Additions
    repository_analyzer_output: Dict[str, Any]
    code_generation_coordinator_output: Dict[str, Any]
    test_execution_output: Dict[str, Any]
    release_planning_output: Dict[str, Any]
    
    current_agent: Annotated[str, reduce_current_agent]
    logs: Annotated[List[Dict[str, Any]], reduce_logs]
    approval_signals: Dict[str, bool]


# Human Approval Gate Helper
def _check_human_approval(state: GraphState, checkpoint_name: str, approval_key: str) -> None:
    if container.settings.REQUIRE_APPROVALS:
        if "approval_signals" not in state or state["approval_signals"] is None:
            state["approval_signals"] = {}
        signals = state["approval_signals"]
        if not signals.get(approval_key):
            logger.info("Human Approval Checkpoint: Awaiting approval for '%s'...", checkpoint_name)
            if container.settings.AUTO_APPROVE:
                logger.info("Human Approval Checkpoint: AUTO_APPROVE is enabled. Auto-approving '%s'.", checkpoint_name)
                signals[approval_key] = True
            else:
                raise WorkflowError(f"Human approval required but not granted for checkpoint: '{checkpoint_name}'")


def _run_agent_with_metrics(state: GraphState, agent_name: str, agent_instance, output_key: str) -> Dict[str, Any]:
    logger.info("Graph Node: %s starting...", agent_name)
    start_time = time.time()
    
    # Reset last metrics to avoid carrying over stale metrics
    container.llm_service.last_metrics = {}
    
    try:
        # Run agent
        updates = agent_instance.run(state)
        node_duration = time.time() - start_time
        
        # Get LLM metrics
        llm_metrics = container.llm_service.last_metrics or {}
        
        # Merge metrics
        metric_data = {
            "agent": agent_name,
            "duration": node_duration,
            "prompt_tokens": llm_metrics.get("prompt_tokens", 0),
            "completion_tokens": llm_metrics.get("completion_tokens", 0),
            "total_tokens": llm_metrics.get("total_tokens", 0),
            "retry_count": llm_metrics.get("retry_count", 0),
            "failure_count": 1 if llm_metrics.get("failure_reason") else 0,
            "success_rate": 1.0,
            "estimated_api_cost": llm_metrics.get("estimated_api_cost", 0.0),
            "llm_latency": llm_metrics.get("llm_latency", 0.0)
        }
        
        repo = container.get_active_repository(container.settings.ENV)
        
        # Save agent log
        repo.save_agent_log(state["idea"], agent_name, updates[output_key])
        
        # Save execution metric
        repo.save_execution_metric(state["idea"], metric_data)
        
        # Save Workflow Timeline / Execution History to Org Record Memory
        timeline_entry = {
            "node": agent_name,
            "timestamp": time.time(),
            "status": "completed",
            "duration": node_duration
        }
        repo.save_org_record(state["idea"], "workflow_timeline", timeline_entry)
        
        # Save organizational decisions for specific agents where applicable
        if agent_name == "CEO":
            repo.save_org_decision(state["idea"], "vision", updates[output_key].get("product_vision", {}))
            repo.save_org_record(state["idea"], "project_memory", {"vision": updates[output_key].get("product_vision", {})})
            container.event_bus.publish("TaskCreated", {"idea": state["idea"], "vision": updates[output_key].get("product_vision", {})})
            
        elif agent_name == "Product Manager":
            repo.save_org_decision(state["idea"], "sprint", updates[output_key].get("sprint_backlog", {}))
            repo.save_org_decision(state["idea"], "requirements", updates[output_key].get("requirements", {}))
            repo.save_org_record(state["idea"], "sprint_history", {"backlog": updates[output_key].get("sprint_backlog", {})})
            
        elif agent_name == "Software Architect":
            repo.save_org_decision(state["idea"], "architecture", updates[output_key].get("architecture_proposal", {}))
            repo.save_org_decision(state["idea"], "tech_stack", updates[output_key].get("tech_stack", {}))
            adr_entry = {
                "decision": "Initial architecture proposal",
                "patterns": updates[output_key].get("architecture_proposal", {}).get("patterns", []),
                "tech_stack": updates[output_key].get("tech_stack", {})
            }
            repo.save_org_record(state["idea"], "adr", adr_entry)
            container.event_bus.publish("ArchitectureApproved", {"idea": state["idea"], "adr": adr_entry})
            
        elif agent_name == "Task Planner":
            repo.save_org_decision(state["idea"], "roadmap", updates[output_key].get("final_roadmap", {}))
            repo.save_org_decision(state["idea"], "risks", updates[output_key].get("risks_and_assumptions", {}))
            
        elif agent_name == "Code Reviewer":
            repo.save_org_decision(state["idea"], "tech_debt", {"concerns": updates[output_key].get("review_report", {}).get("technical_debt_concerns", [])})
            repo.save_org_record(state["idea"], "tech_debt", {"concerns": updates[output_key].get("review_report", {}).get("technical_debt_concerns", [])})
            container.event_bus.publish("ReviewCompleted", {"idea": state["idea"], "report": updates[output_key].get("review_report", {})})
            
        elif agent_name == "QA Engineer":
            container.event_bus.publish("QACompleted", {"idea": state["idea"], "plan": updates[output_key].get("qa_plan", {})})
            
        elif agent_name == "Release Planning":
            container.event_bus.publish("ReleasePrepared", {"idea": state["idea"], "release": updates[output_key].get("release_plan", {})})
            
        logs = state.get("logs", [])
        logs.append({"agent": agent_name, "status": "completed"})
        updates["logs"] = logs
        return updates
        
    except Exception as e:
        logger.exception("%s node execution failed", agent_name)
        # Log failure history to Org Record Memory
        repo = container.get_active_repository(container.settings.ENV)
        failure_entry = {
            "node": agent_name,
            "timestamp": time.time(),
            "error": str(e)
        }
        repo.save_org_record(state["idea"], "failure_history", failure_entry)
        raise WorkflowError(f"{agent_name} node error: {str(e)}") from e


# --- Node functions ---

def run_ceo_node(state: GraphState) -> Dict[str, Any]:
    return _run_agent_with_metrics(state, "CEO", container.ceo_agent, "ceo_output")

def run_pm_node(state: GraphState) -> Dict[str, Any]:
    _check_human_approval(state, "Sprint Backlog Gate", "sprint_approved")
    return _run_agent_with_metrics(state, "Product Manager", container.pm_agent, "pm_output")

def run_architect_node(state: GraphState) -> Dict[str, Any]:
    _check_human_approval(state, "System Architecture Gate", "architecture_approved")
    return _run_agent_with_metrics(state, "Software Architect", container.architect_agent, "architect_output")

def run_planner_node(state: GraphState) -> Dict[str, Any]:
    return _run_agent_with_metrics(state, "Task Planner", container.planner_agent, "planner_output")

def run_backend_node(state: GraphState) -> Dict[str, Any]:
    return _run_agent_with_metrics(state, "Backend Engineer", container.backend_agent, "backend_output")

def run_frontend_node(state: GraphState) -> Dict[str, Any]:
    return _run_agent_with_metrics(state, "Frontend Engineer", container.frontend_agent, "frontend_output")

def run_backend_dev_node(state: GraphState) -> Dict[str, Any]:
    return _run_agent_with_metrics(state, "Backend Developer", container.backend_dev_agent, "backend_dev_output")

def run_frontend_dev_node(state: GraphState) -> Dict[str, Any]:
    return _run_agent_with_metrics(state, "Frontend Developer", container.frontend_dev_agent, "frontend_dev_output")

def run_repo_analyzer_node(state: GraphState) -> Dict[str, Any]:
    return _run_agent_with_metrics(state, "Repository Analyzer", container.repo_analyzer_agent, "repository_analyzer_output")

def run_code_gen_coordinator_node(state: GraphState) -> Dict[str, Any]:
    return _run_agent_with_metrics(state, "Code Generation Coordinator", container.code_gen_coordinator_agent, "code_generation_coordinator_output")

def run_reviewer_node(state: GraphState) -> Dict[str, Any]:
    return _run_agent_with_metrics(state, "Code Reviewer", container.reviewer_agent, "reviewer_output")

# Parallel branches:
def run_qa_node(state: GraphState) -> Dict[str, Any]:
    return _run_agent_with_metrics(state, "QA Engineer", container.qa_agent, "qa_output")

def run_doc_node(state: GraphState) -> Dict[str, Any]:
    return _run_agent_with_metrics(state, "Documentation Agent", container.doc_agent, "doc_output")

def run_static_analysis_node(state: GraphState) -> Dict[str, Any]:
    return _run_agent_with_metrics(state, "Static Analysis", container.static_analysis_agent, "static_analysis_output")

def run_release_planning_node(state: GraphState) -> Dict[str, Any]:
    _check_human_approval(state, "Deployment Release Gate", "release_approved")
    return _run_agent_with_metrics(state, "Release Planning", container.release_planning_agent, "release_planning_output")

def run_test_execution_node(state: GraphState) -> Dict[str, Any]:
    return _run_agent_with_metrics(state, "Test Execution", container.test_execution_agent, "test_execution_output")

def run_git_strategy_node(state: GraphState) -> Dict[str, Any]:
    return _run_agent_with_metrics(state, "Git Strategist", container.git_strategist_agent, "git_strategy_output")

# Join node:
def run_devops_node(state: GraphState) -> Dict[str, Any]:
    return _run_agent_with_metrics(state, "DevOps Planner", container.devops_agent, "devops_output")


def compile_workflow():
    """
    Assembles the StateGraph connecting the 18 nodes including Phase 4 Parallel execution paths.
    """
    workflow = StateGraph(GraphState)
    
    # Add nodes
    workflow.add_node("ceo", run_ceo_node)
    workflow.add_node("pm", run_pm_node)
    workflow.add_node("architect", run_architect_node)
    workflow.add_node("planner", run_planner_node)
    workflow.add_node("backend", run_backend_node)
    workflow.add_node("frontend", run_frontend_node)
    workflow.add_node("backend_dev", run_backend_dev_node)
    workflow.add_node("frontend_dev", run_frontend_dev_node)
    workflow.add_node("repo_analyzer", run_repo_analyzer_node)
    workflow.add_node("code_gen_coordinator", run_code_gen_coordinator_node)
    workflow.add_node("reviewer", run_reviewer_node)
    workflow.add_node("qa", run_qa_node)
    workflow.add_node("test_execution", run_test_execution_node)
    workflow.add_node("doc", run_doc_node)
    workflow.add_node("static_analysis", run_static_analysis_node)
    workflow.add_node("release_planning", run_release_planning_node)
    workflow.add_node("git_strategist", run_git_strategy_node)
    workflow.add_node("devops", run_devops_node)
    
    # Sequential planning & execution sequencing
    workflow.set_entry_point("ceo")
    workflow.add_edge("ceo", "pm")
    workflow.add_edge("pm", "architect")
    workflow.add_edge("architect", "planner")
    workflow.add_edge("planner", "backend")
    workflow.add_edge("backend", "frontend")
    workflow.add_edge("frontend", "backend_dev")
    workflow.add_edge("backend_dev", "frontend_dev")
    workflow.add_edge("frontend_dev", "repo_analyzer")
    workflow.add_edge("repo_analyzer", "code_gen_coordinator")
    workflow.add_edge("code_gen_coordinator", "reviewer")
    
    # Fan-out to parallel validation tracks
    workflow.add_edge("reviewer", "qa")
    workflow.add_edge("reviewer", "doc")
    workflow.add_edge("reviewer", "static_analysis")
    workflow.add_edge("reviewer", "release_planning")
    workflow.add_edge("reviewer", "git_strategist")
    
    # QA flows to test_execution
    workflow.add_edge("qa", "test_execution")
    
    # Fan-in merging parallel outputs back to DevOps
    workflow.add_edge("test_execution", "devops")
    workflow.add_edge("doc", "devops")
    workflow.add_edge("static_analysis", "devops")
    workflow.add_edge("release_planning", "devops")
    workflow.add_edge("git_strategist", "devops")
    
    workflow.add_edge("devops", END)
    
    return workflow.compile()


# Event Bus Logger Subscriptions Setup
def _setup_event_bus_subscriptions():
    def log_task_created(data):
        logger.info("[EventBus Subscriber] TaskCreated event: %s", data)
    def log_architecture_approved(data):
        logger.info("[EventBus Subscriber] ArchitectureApproved event: %s", data)
    def log_review_completed(data):
        logger.info("[EventBus Subscriber] ReviewCompleted event: %s", data)
    def log_qa_completed(data):
        logger.info("[EventBus Subscriber] QACompleted event: %s", data)
    def log_release_prepared(data):
        logger.info("[EventBus Subscriber] ReleasePrepared event: %s", data)

    container.event_bus.subscribe("TaskCreated", log_task_created)
    container.event_bus.subscribe("ArchitectureApproved", log_architecture_approved)
    container.event_bus.subscribe("ReviewCompleted", log_review_completed)
    container.event_bus.subscribe("QACompleted", log_qa_completed)
    container.event_bus.subscribe("ReleasePrepared", log_release_prepared)

_setup_event_bus_subscriptions()


# Singleton workflow instance
compiled_graph = compile_workflow()

def run_engineering_workflow(idea: str, repo_mode: str = "memory") -> FullEngineeringPlan:
    """
    Executes the compiled LangGraph workflow from start to finish and packages
    the output into the unified FullEngineeringPlan schema.
    """
    logger.info("Starting execution of ForgeAI Phase 4 flow for idea: '%s'", idea)
    
    start_time = time.time()
    
    # Define start state
    initial_state: GraphState = {
        "idea": idea,
        "ceo_output": {},
        "pm_output": {},
        "architect_output": {},
        "planner_output": {},
        "backend_output": {},
        "frontend_output": {},
        "qa_output": {},
        "reviewer_output": {},
        "doc_output": {},
        "backend_dev_output": {},
        "frontend_dev_output": {},
        "devops_output": {},
        "git_strategy_output": {},
        "static_analysis_output": {},
        
        # Phase 4 outputs
        "repository_analyzer_output": {},
        "code_generation_coordinator_output": {},
        "test_execution_output": {},
        "release_planning_output": {},
        
        "current_agent": "CEO",
        "logs": [],
        "approval_signals": {
            "sprint_approved": True,
            "architecture_approved": True,
            "release_approved": True
        }
    }
    
    # Execute graph
    result_state = compiled_graph.invoke(initial_state)
    
    logger.info("LangGraph workflow finished. Packaging Phase 4 results.")
    
    # Combine outputs into FullEngineeringPlan Pydantic model
    plan = FullEngineeringPlan(
        idea=idea,
        product_vision=result_state["ceo_output"]["product_vision"],
        requirements=result_state["pm_output"]["requirements"],
        personas=result_state["pm_output"]["personas"],
        user_stories=result_state["pm_output"]["user_stories"],
        epics=result_state["pm_output"]["epics"],
        sprint_backlog=result_state["planner_output"]["refined_backlog"],
        tech_stack=result_state["architect_output"]["tech_stack"],
        architecture_proposal=result_state["architect_output"]["architecture_proposal"],
        database_proposal=result_state["architect_output"]["database_proposal"],
        api_proposal=result_state["architect_output"]["api_proposal"],
        folder_structure=result_state["architect_output"]["folder_structure"],
        development_roadmap=result_state["planner_output"]["final_roadmap"],
        risks_and_assumptions=result_state["planner_output"]["risks_and_assumptions"],
        
        # Phase 2 Additions
        backend_plan=result_state["backend_output"]["backend_plan"],
        frontend_plan=result_state["frontend_output"]["frontend_plan"],
        qa_plan=result_state["qa_output"]["qa_plan"],
        review_report=result_state["reviewer_output"]["review_report"],
        documentation_plan=result_state["doc_output"]["documentation_plan"],

        # Phase 3 Additions
        backend_dev_plan=result_state["backend_dev_output"]["backend_dev_plan"],
        frontend_dev_plan=result_state["frontend_dev_output"]["frontend_dev_plan"],
        devops_plan=result_state["devops_output"]["devops_plan"],
        git_strategy_plan=result_state["git_strategy_output"]["git_strategy_plan"],
        static_analysis_plan=result_state["static_analysis_output"]["static_analysis_plan"],
        
        # Phase 4 Additions
        repository_analyzer_plan=result_state["repository_analyzer_output"]["repository_analyzer_plan"],
        code_generation_coordinator_plan=result_state["code_generation_coordinator_output"]["code_generation_coordinator_plan"],
        test_execution_plan=result_state["test_execution_output"]["test_execution_plan"],
        release_plan=result_state["release_planning_output"]["release_plan"]
    )
    
    active_repo = container.get_active_repository(repo_mode)
    active_repo.save_plan(idea, plan.model_dump())
    
    # Record overall workflow duration, token sum, cost sum, success rate
    total_workflow_duration = time.time() - start_time
    
    all_node_metrics = active_repo.get_execution_metrics(idea)
    total_prompt_tokens = sum(m.get("prompt_tokens", 0) for m in all_node_metrics)
    total_completion_tokens = sum(m.get("completion_tokens", 0) for m in all_node_metrics)
    total_total_tokens = sum(m.get("total_tokens", 0) for m in all_node_metrics)
    total_retry_count = sum(m.get("retry_count", 0) for m in all_node_metrics)
    total_failures = sum(m.get("failure_count", 0) for m in all_node_metrics)
    total_cost = sum(m.get("estimated_api_cost", 0.0) for m in all_node_metrics)
    success_rate = sum(m.get("success_rate", 1.0) for m in all_node_metrics) / max(len(all_node_metrics), 1)
    
    workflow_metric = {
        "agent": "Workflow",
        "duration": total_workflow_duration,
        "prompt_tokens": total_prompt_tokens,
        "completion_tokens": total_completion_tokens,
        "total_tokens": total_total_tokens,
        "retry_count": total_retry_count,
        "failure_count": total_failures,
        "success_rate": success_rate,
        "estimated_api_cost": total_cost,
        "llm_latency": sum(m.get("llm_latency", 0.0) for m in all_node_metrics)
    }
    active_repo.save_execution_metric(idea, workflow_metric)
    
    # Record execution history to Org Record Memory
    active_repo.save_org_record(idea, "execution_history", {
        "timestamp": time.time(),
        "total_duration": total_workflow_duration,
        "total_cost": total_cost,
        "success": True
    })
    
    logger.info("Workflow execution metrics and history logged successfully.")
    return plan
