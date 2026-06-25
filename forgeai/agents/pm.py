import json
import logging
from typing import Dict, Any

from forgeai.agents.base import BaseAgent
from forgeai.models.agent_state import PMOutput
from forgeai.prompts.templates import PM_SYSTEM_PROMPT, PM_USER_PROMPT

from forgeai.services.registry import register_agent

logger = logging.getLogger(__name__)

@register_agent("Product Manager")
class PMAgent(BaseAgent):
    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        idea = state.get("idea", "")
        ceo_output = state.get("ceo_output", {})
        logger.info("PM Agent: Designing detailed backlog for idea: '%s'", idea)
        
        ceo_vision_str = json.dumps(ceo_output, indent=2)
        user_prompt = PM_USER_PROMPT.format(
            idea=idea,
            ceo_vision_json=ceo_vision_str
        )
        
        pm_result = self.llm_service.generate_json(
            system_prompt=PM_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=PMOutput
        )
        
        logger.info("PM Agent: Completed requirements and backlog definition.")
        return {
            "pm_output": pm_result.model_dump(),
            "current_agent": "Software Architect"
        }
