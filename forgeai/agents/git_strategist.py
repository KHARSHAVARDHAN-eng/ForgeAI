import json
import logging
from typing import Dict, Any

from forgeai.agents.base import BaseAgent
from forgeai.models.agent_state import GitStrategyOutput
from forgeai.prompts.templates import GIT_STRATEGIST_SYSTEM_PROMPT, GIT_STRATEGIST_USER_PROMPT

from forgeai.services.registry import register_agent

logger = logging.getLogger(__name__)

@register_agent("Git Strategist")
class GitStrategistAgent(BaseAgent):
    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        idea = state.get("idea", "")
        roadmap = state.get("planner_output", {}).get("final_roadmap", {})
        
        logger.info("Git Strategist Agent: Creating Git branching strategy for: '%s'", idea)
        
        user_prompt = GIT_STRATEGIST_USER_PROMPT.format(
            idea=idea,
            sprint_roadmap_json=json.dumps(roadmap, indent=2)
        )
        
        result = self.llm_service.generate_json(
            system_prompt=GIT_STRATEGIST_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=GitStrategyOutput
        )
        
        logger.info("Git Strategist Agent: Completed branch and PR sequence plans.")
        return {
            "git_strategy_output": result.model_dump(),
            "current_agent": "Static Analysis"
        }
