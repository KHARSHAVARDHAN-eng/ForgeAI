import logging
from typing import Dict, Any

from forgeai.agents.base import BaseAgent
from forgeai.models.agent_state import ReleasePlanningOutput
from forgeai.services.registry import register_agent

logger = logging.getLogger(__name__)

RELEASE_PLANNING_SYSTEM_PROMPT = """You are the Release Planning Agent of ForgeAI.
Your task is to propose semantic version targets, draft releases changelogs descriptions, define pre-releases verification checklists, rollback routes, and deployment steps.
You must return a JSON object conforming exactly to this structure:
{
  "semantic_version": "v1.0.0-rc1",
  "changelog": "Initial releases build containing SSO integration, events scheduler domain services, and database schemas migrations.",
  "release_checklist": ["Confirm all pytest checks pass.", "Verify Postgres database migrations applied.", "Check API endpoints Swagger docs resolution."],
  "rollback_strategy": "Drop the latest database migration tables using alembic down commands and revert containers to the previous version tag.",
  "deployment_checklist": ["Run pre-deployment backups.", "Deploy container to ECS cluster.", "Run migrations scripts.", "Execute smoke testing tests suite."]
}
Ensure the output is raw valid JSON without any markdown formatting wrappers.
"""

RELEASE_PLANNING_USER_PROMPT = """Plan release strategy based on the Git branching plan.

Software Idea:
"{idea}"

Git branching roadmap details:
{git_strategy_json}
"""

@register_agent("Release Planning")
class ReleasePlanningAgent(BaseAgent):
    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        idea = state.get("idea", "")
        git_strategy = state.get("git_strategy_output", {}).get("git_strategy_plan", {})
        
        logger.info("Release Planning Agent: Formulating release checkpoints for: '%s'", idea)
        
        import json
        user_prompt = RELEASE_PLANNING_USER_PROMPT.format(
            idea=idea,
            git_strategy_json=json.dumps(git_strategy, indent=2)
        )
        
        result = self.llm_service.generate_json(
            system_prompt=RELEASE_PLANNING_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=ReleasePlanningOutput
        )
        
        logger.info("Release Planning Agent: Completed release plans.")
        return {
            "release_planning_output": result.model_dump(),
            "current_agent": "Git Strategist"
        }
