import json
import logging
from typing import Dict, Any

from forgeai.agents.base import BaseAgent
from forgeai.models.agent_state import PlannerOutput
from forgeai.prompts.templates import PLANNER_SYSTEM_PROMPT, PLANNER_USER_PROMPT

from forgeai.services.registry import register_agent

logger = logging.getLogger(__name__)

@register_agent("Task Planner")
class TaskPlannerAgent(BaseAgent):
    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        idea = state.get("idea", "")
        pm_output = state.get("pm_output", {})
        architect_output = state.get("architect_output", {})
        
        logger.info("Task Planner Agent: Creating chronological roadmap and task sequencing for: '%s'", idea)
        
        pm_backlog_str = json.dumps(pm_output.get("sprint_backlog", {}), indent=2)
        architect_proposal_str = json.dumps(architect_output, indent=2)
        
        user_prompt = PLANNER_USER_PROMPT.format(
            idea=idea,
            pm_backlog_json=pm_backlog_str,
            architect_proposal_json=architect_proposal_str
        )
        
        planner_result = self.llm_service.generate_json(
            system_prompt=PLANNER_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=PlannerOutput
        )
        
        logger.info("Task Planner Agent: Backlog refinement and risk analysis completed.")
        return {
            "planner_output": planner_result.model_dump(),
            "current_agent": "Done"
        }
