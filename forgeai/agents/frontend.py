import json
import logging
from typing import Dict, Any

from forgeai.agents.base import BaseAgent
from forgeai.models.agent_state import FrontendOutput
from forgeai.prompts.templates import FRONTEND_SYSTEM_PROMPT, FRONTEND_USER_PROMPT

from forgeai.services.registry import register_agent

logger = logging.getLogger(__name__)

@register_agent("Frontend Engineer")
class FrontendEngineerAgent(BaseAgent):
    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        idea = state.get("idea", "")
        pm_requirements = state.get("pm_output", {}).get("requirements", {})
        architecture = state.get("architect_output", {})
        
        logger.info("Frontend Engineer: Formulating UI strategy for: '%s'", idea)
        
        user_prompt = FRONTEND_USER_PROMPT.format(
            idea=idea,
            pm_requirements_json=json.dumps(pm_requirements, indent=2),
            architecture_json=json.dumps(architecture, indent=2)
        )
        
        frontend_result = self.llm_service.generate_json(
            system_prompt=FRONTEND_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=FrontendOutput
        )
        
        logger.info("Frontend Engineer: Completed UI structure design.")
        return {
            "frontend_output": frontend_result.model_dump(),
            "current_agent": "QA Engineer"
        }
