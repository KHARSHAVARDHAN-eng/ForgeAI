import logging
from typing import Optional
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

from forgeai.core.config import settings
from forgeai.models.agent_state import FullEngineeringPlan
from forgeai.workflows.execution_flow import run_engineering_workflow
from forgeai.services.di import container

logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    description="Autonomous Software Engineering Organization workflow engine.",
    version="1.0.0"
)

class PlanRequest(BaseModel):
    idea: str = Field(..., description="High-level software product idea.")
    repo_mode: Optional[str] = Field(
        default="memory",
        description="Active storage mode: 'memory', 'postgres', 'redis', or 'vector'."
    )

class PlanResponse(BaseModel):
    success: bool
    plan: FullEngineeringPlan

@app.get("/health")
def health_check():
    return {"status": "ok", "app": settings.APP_NAME, "env": settings.ENV}

@app.post("/api/v1/plan", response_model=PlanResponse)
def trigger_plan(request: PlanRequest):
    """
    Triggers the LangGraph workflow to convert a software idea into a detailed backlog plan.
    """
    logger.info("REST: Trigger plan request received for idea: '%s'", request.idea)
    
    if not request.idea.strip():
        raise HTTPException(status_code=400, detail="Idea field cannot be empty.")
        
    try:
        plan = run_engineering_workflow(request.idea, repo_mode=request.repo_mode or "memory")
        return PlanResponse(success=True, plan=plan)
    except Exception as e:
        logger.exception("Error executing planning workflow")
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred during workflow execution: {str(e)}"
        )

@app.get("/api/v1/plan", response_model=PlanResponse)
def get_plan(
    idea: str = Query(..., description="The software idea name."),
    repo_mode: str = Query(default="memory", description="Active storage mode.")
):
    """
    Retrieves a previously compiled plan from the selected shared memory repository.
    """
    logger.info("REST: Fetch plan request for idea: '%s'", idea)
    
    try:
        active_repo = container.get_active_repository(repo_mode)
        plan_data = active_repo.get_plan(idea)
        
        if not plan_data:
            raise HTTPException(
                status_code=404,
                detail=f"No plan found for idea: '{idea}' in {repo_mode} repository."
            )
            
        plan = FullEngineeringPlan.model_validate(plan_data)
        return PlanResponse(success=True, plan=plan)
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Error fetching plan")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve plan: {str(e)}"
        )

@app.get("/api/v1/logs")
def get_logs(
    idea: str = Query(..., description="The software idea name."),
    repo_mode: str = Query(default="memory", description="Active storage mode.")
):
    """
    Retrieves execution logs for all agents involved in compiling the plan for a given idea.
    """
    logger.info("REST: Fetch logs request for idea: '%s'", idea)
    
    try:
        active_repo = container.get_active_repository(repo_mode)
        logs = active_repo.get_agent_logs(idea)
        return {"idea": idea, "logs": logs}
    except Exception as e:
        logger.exception("Error fetching agent logs")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve agent logs: {str(e)}"
        )
