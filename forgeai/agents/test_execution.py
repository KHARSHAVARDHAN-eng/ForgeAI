import logging
from typing import Dict, Any

from forgeai.agents.base import BaseAgent
from forgeai.models.agent_state import TestExecutionOutput
from forgeai.services.registry import register_agent

logger = logging.getLogger(__name__)

TEST_EXECUTION_SYSTEM_PROMPT = """You are the Test Execution Agent of ForgeAI.
Your task is to establish test coverage gates, describe unit, integration, and acceptance tests sequences, and configure regressions checks parameters.
You must return a JSON object conforming exactly to this structure:
{
  "unit_tests_plan": ["Verify user SSO auth models data formatting.", "Validate date range scheduler overlaps limits."],
  "integration_tests_plan": ["Verify routers endpoint to Postgres DB schema data pipeline flow.", "Validate Redis cache eviction check paths."],
  "acceptance_tests_plan": ["Simulate whole E2E user session event listings RSVP path."],
  "coverage_goals": {
    "controllers": 85.0,
    "services": 90.0,
    "repositories": 80.0
  },
  "regression_strategy": ["Run full tests suite on every main branch pull merge requests.", "Scan APIs responses structures regression checks logs."]
}
Ensure the output is raw valid JSON without any markdown formatting wrappers.
"""

TEST_EXECUTION_USER_PROMPT = """Create execution test cases based on the QA plan.

Software Idea:
"{idea}"

QA plan requirements details:
{qa_plan_json}
"""

@register_agent("Test Execution")
class TestExecutionAgent(BaseAgent):
    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        idea = state.get("idea", "")
        qa_plan = state.get("qa_output", {}).get("qa_plan", {})
        
        logger.info("Test Execution Agent: Formulating test coordinates for: '%s'", idea)
        
        import json
        user_prompt = TEST_EXECUTION_USER_PROMPT.format(
            idea=idea,
            qa_plan_json=json.dumps(qa_plan, indent=2)
        )
        
        result = self.llm_service.generate_json(
            system_prompt=TEST_EXECUTION_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=TestExecutionOutput
        )
        
        logger.info("Test Execution Agent: Completed test configurations plan.")
        return {
            "test_execution_output": result.model_dump(),
            "current_agent": "Git Strategist"
        }
