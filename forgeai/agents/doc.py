import json
import logging
from typing import Dict, Any

from forgeai.agents.base import BaseAgent
from forgeai.models.agent_state import DocOutput
from forgeai.prompts.templates import DOC_SYSTEM_PROMPT, DOC_USER_PROMPT

from forgeai.services.registry import register_agent

logger = logging.getLogger(__name__)

@register_agent("Documentation Agent")
class DocumentationAgent(BaseAgent):
    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        idea = state.get("idea", "")
        tech_stack = state.get("architect_output", {}).get("tech_stack", {})
        
        logger.info("Documentation Agent: Formulating reference layout plans for: '%s'", idea)
        
        user_prompt = DOC_USER_PROMPT.format(
            idea=idea,
            tech_stack_json=json.dumps(tech_stack, indent=2)
        )
        
        doc_result = self.llm_service.generate_json(
            system_prompt=DOC_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=DocOutput
        )
        
        logger.info("Documentation Agent: Completed documentation blueprints.")
        return {
            "doc_output": doc_result.model_dump(),
            "current_agent": "Done"
        }
