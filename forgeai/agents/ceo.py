import logging
from typing import Dict, Any

from forgeai.agents.base import BaseAgent
from forgeai.models.agent_state import CEOOutput
from forgeai.prompts.templates import CEO_SYSTEM_PROMPT, CEO_USER_PROMPT

from forgeai.services.registry import register_agent

logger = logging.getLogger(__name__)

@register_agent("CEO")
class CEOAgent(BaseAgent):
    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        idea = state.get("idea", "")
        logger.info("CEO Agent: Starting strategic planning for idea: '%s'", idea)
        
        user_prompt = CEO_USER_PROMPT.format(idea=idea)
        
        # LLM structured call returning CEOOutput model
        ceo_result = self.llm_service.generate_json(
            system_prompt=CEO_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=CEOOutput
        )
        
        logger.info("CEO Agent: Completed successfully.")
        return {
            "ceo_output": ceo_result.model_dump(),
            "current_agent": "Product Manager"
        }
