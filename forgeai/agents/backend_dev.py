import json
import logging
from typing import Dict, Any

from forgeai.agents.base import BaseAgent
from forgeai.models.agent_state import BackendDevOutput
from forgeai.prompts.templates import BACKEND_DEV_SYSTEM_PROMPT, BACKEND_DEV_USER_PROMPT

from forgeai.services.registry import register_agent

logger = logging.getLogger(__name__)

@register_agent("Backend Developer")
class BackendDeveloperAgent(BaseAgent):
    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        idea = state.get("idea", "")
        backend_plan = state.get("backend_output", {}).get("backend_plan", {})
        
        logger.info("Backend Developer Agent: Creating backend implementation plan for: '%s'", idea)
        
        user_prompt = BACKEND_DEV_USER_PROMPT.format(
            idea=idea,
            backend_plan_json=json.dumps(backend_plan, indent=2)
        )
        
        result = self.llm_service.generate_json(
            system_prompt=BACKEND_DEV_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=BackendDevOutput
        )
        
        logger.info("Backend Developer Agent: Completed task details.")
        return {
            "backend_dev_output": result.model_dump(),
            "current_agent": "Frontend Developer"
        }
