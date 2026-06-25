import logging
from typing import Dict, Any

from forgeai.agents.base import BaseAgent
from forgeai.models.agent_state import CodeGenerationCoordinatorOutput
from forgeai.services.registry import register_agent

logger = logging.getLogger(__name__)

CODE_GEN_COORD_SYSTEM_PROMPT = """You are the Code Generation Coordinator Agent of ForgeAI.
Your task is to organize implementation sequences, define step-by-step developer code building orders, and estimate engineering efforts for development.
You must return a JSON object conforming exactly to this structure:
{
  "implementation_sequence": ["Step 1: Set up core schemas", "Step 2: Implement auth logic and endpoints", "Step 3: Event listings CRUD integration"],
  "development_order": ["app/core/db.py", "app/models/user.py", "app/services/auth.py", "app/controllers/auth.py"],
  "effort_estimation": "18 story points (~3 weeks development iteration)",
  "coordination_notes": "Establish domain DB connections before API controllers logic set."
}
Ensure the output is raw valid JSON without any markdown formatting wrappers.
"""

CODE_GEN_COORD_USER_PROMPT = """Coordinate execution plans based on the backend plan.

Software Idea:
"{idea}"

Backend Developer Plan details:
{backend_dev_plan_json}
"""

@register_agent("Code Generation Coordinator")
class CodeGenerationCoordinatorAgent(BaseAgent):
    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        idea = state.get("idea", "")
        backend_dev_plan = state.get("backend_dev_output", {}).get("backend_dev_plan", {})
        
        logger.info("Code Generation Coordinator: Coordinating code assembly for: '%s'", idea)
        
        import json
        user_prompt = CODE_GEN_COORD_USER_PROMPT.format(
            idea=idea,
            backend_dev_plan_json=json.dumps(backend_dev_plan, indent=2)
        )
        
        result = self.llm_service.generate_json(
            system_prompt=CODE_GEN_COORD_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=CodeGenerationCoordinatorOutput
        )
        
        logger.info("Code Generation Coordinator: Completed sequencing.")
        return {
            "code_generation_coordinator_output": result.model_dump(),
            "current_agent": "Code Reviewer"
        }
