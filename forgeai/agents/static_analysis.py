import json
import logging
from typing import Dict, Any

from forgeai.agents.base import BaseAgent
from forgeai.models.agent_state import StaticAnalysisOutput
from forgeai.prompts.templates import STATIC_ANALYSIS_SYSTEM_PROMPT, STATIC_ANALYSIS_USER_PROMPT

from forgeai.services.registry import register_agent

logger = logging.getLogger(__name__)

@register_agent("Static Analysis")
class StaticAnalysisAgent(BaseAgent):
    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        idea = state.get("idea", "")
        tech_stack = state.get("architect_output", {}).get("tech_stack", {})
        
        logger.info("Static Analysis Agent: Formulating code quality gates for: '%s'", idea)
        
        user_prompt = STATIC_ANALYSIS_USER_PROMPT.format(
            idea=idea,
            tech_stack_json=json.dumps(tech_stack, indent=2)
        )
        
        result = self.llm_service.generate_json(
            system_prompt=STATIC_ANALYSIS_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=StaticAnalysisOutput
        )
        
        logger.info("Static Analysis Agent: Completed static analysis strategy.")
        return {
            "static_analysis_output": result.model_dump(),
            "current_agent": "DevOps Planner"
        }
