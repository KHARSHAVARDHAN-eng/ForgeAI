import json
import logging
from typing import Dict, Any

from forgeai.agents.base import BaseAgent
from forgeai.models.agent_state import ArchitectOutput
from forgeai.prompts.templates import ARCHITECT_SYSTEM_PROMPT, ARCHITECT_USER_PROMPT

from forgeai.services.registry import register_agent

logger = logging.getLogger(__name__)

@register_agent("Software Architect")
class ArchitectAgent(BaseAgent):
    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        idea = state.get("idea", "")
        pm_output = state.get("pm_output", {})
        logger.info("Architect Agent: Designing system architecture for: '%s'", idea)
        
        pm_requirements_str = json.dumps(pm_output.get("requirements", {}), indent=2)
        user_prompt = ARCHITECT_USER_PROMPT.format(
            idea=idea,
            pm_requirements_json=pm_requirements_str
        )
        
        architect_result = self.llm_service.generate_json(
            system_prompt=ARCHITECT_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=ArchitectOutput
        )
        
        logger.info("Architect Agent: Completed technical system design.")
        return {
            "architect_output": architect_result.model_dump(),
            "current_agent": "Task Planner"
        }
