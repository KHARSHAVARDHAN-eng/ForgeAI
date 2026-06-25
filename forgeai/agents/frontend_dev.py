import json
import logging
from typing import Dict, Any

from forgeai.agents.base import BaseAgent
from forgeai.models.agent_state import FrontendDevOutput
from forgeai.prompts.templates import FRONTEND_DEV_SYSTEM_PROMPT, FRONTEND_DEV_USER_PROMPT

from forgeai.services.registry import register_agent

logger = logging.getLogger(__name__)

@register_agent("Frontend Developer")
class FrontendDeveloperAgent(BaseAgent):
    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        idea = state.get("idea", "")
        frontend_plan = state.get("frontend_output", {}).get("frontend_plan", {})
        
        logger.info("Frontend Developer Agent: Creating frontend component tasks for: '%s'", idea)
        
        user_prompt = FRONTEND_DEV_USER_PROMPT.format(
            idea=idea,
            frontend_plan_json=json.dumps(frontend_plan, indent=2)
        )
        
        result = self.llm_service.generate_json(
            system_prompt=FRONTEND_DEV_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=FrontendDevOutput
        )
        
        logger.info("Frontend Developer Agent: Completed component layout/roadmap tasks.")
        return {
            "frontend_dev_output": result.model_dump(),
            "current_agent": "QA Engineer"
        }
