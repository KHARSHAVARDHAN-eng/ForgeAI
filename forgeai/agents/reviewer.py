import json
import logging
from typing import Dict, Any

from forgeai.agents.base import BaseAgent
from forgeai.models.agent_state import ReviewerOutput
from forgeai.prompts.templates import REVIEWER_SYSTEM_PROMPT, REVIEWER_USER_PROMPT

from forgeai.services.registry import register_agent

logger = logging.getLogger(__name__)

@register_agent("Code Reviewer")
class CodeReviewAgent(BaseAgent):
    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        idea = state.get("idea", "")
        backend_plan = state.get("backend_output", {})
        frontend_plan = state.get("frontend_output", {})
        
        logger.info("Code Reviewer: Checking code blueprints for design violations: '%s'", idea)
        
        user_prompt = REVIEWER_USER_PROMPT.format(
            idea=idea,
            backend_plan_json=json.dumps(backend_plan, indent=2),
            frontend_plan_json=json.dumps(frontend_plan, indent=2)
        )
        
        reviewer_result = self.llm_service.generate_json(
            system_prompt=REVIEWER_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=ReviewerOutput
        )
        
        logger.info("Code Reviewer: Review audit compiled.")
        return {
            "reviewer_output": reviewer_result.model_dump(),
            "current_agent": "Documentation"
        }
