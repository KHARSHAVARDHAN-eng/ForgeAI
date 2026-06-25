import json
import logging
from typing import Dict, Any

from forgeai.agents.base import BaseAgent
from forgeai.models.agent_state import BackendOutput
from forgeai.prompts.templates import BACKEND_SYSTEM_PROMPT, BACKEND_USER_PROMPT

from forgeai.services.registry import register_agent

logger = logging.getLogger(__name__)

@register_agent("Backend Engineer")
class BackendEngineerAgent(BaseAgent):
    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        idea = state.get("idea", "")
        sprint_backlog = state.get("pm_output", {}).get("sprint_backlog", {})
        architecture = state.get("architect_output", {})
        
        logger.info("Backend Engineer: Creating backend design plan for: '%s'", idea)
        
        user_prompt = BACKEND_USER_PROMPT.format(
            idea=idea,
            sprint_backlog_json=json.dumps(sprint_backlog, indent=2),
            architecture_json=json.dumps(architecture, indent=2)
        )
        
        backend_result = self.llm_service.generate_json(
            system_prompt=BACKEND_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=BackendOutput
        )
        
        logger.info("Backend Engineer: Completed design specification.")
        return {
            "backend_output": backend_result.model_dump(),
            "current_agent": "Frontend Engineer"
        }
