import json
import logging
from typing import Dict, Any

from forgeai.agents.base import BaseAgent
from forgeai.models.agent_state import QAOutput
from forgeai.prompts.templates import QA_SYSTEM_PROMPT, QA_USER_PROMPT

from forgeai.services.registry import register_agent

logger = logging.getLogger(__name__)

@register_agent("QA Engineer")
class QAEngineerAgent(BaseAgent):
    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        idea = state.get("idea", "")
        pm_requirements = state.get("pm_output", {}).get("requirements", {})
        api_proposal = state.get("architect_output", {}).get("api_proposal", {})
        
        logger.info("QA Engineer: Compiling test plans for: '%s'", idea)
        
        user_prompt = QA_USER_PROMPT.format(
            idea=idea,
            pm_requirements_json=json.dumps(pm_requirements, indent=2),
            api_proposal_json=json.dumps(api_proposal, indent=2)
        )
        
        qa_result = self.llm_service.generate_json(
            system_prompt=QA_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=QAOutput
        )
        
        logger.info("QA Engineer: Test specifications compiled successfully.")
        return {
            "qa_output": qa_result.model_dump(),
            "current_agent": "Code Reviewer"
        }
