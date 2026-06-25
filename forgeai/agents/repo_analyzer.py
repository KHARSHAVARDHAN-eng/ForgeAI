import logging
from typing import Dict, Any

from forgeai.agents.base import BaseAgent
from forgeai.models.agent_state import RepositoryAnalyzerOutput
from forgeai.services.registry import register_agent

logger = logging.getLogger(__name__)

REPO_ANALYZER_SYSTEM_PROMPT = """You are the Repository Analyzer Agent of ForgeAI.
Your task is to inspect the software repository structure, detect languages and frameworks, analyze dependencies, evaluate technical debt, and find gaps in tests/docs.
You must return a JSON object conforming exactly to this structure:
{
  "detected_frameworks": ["FastAPI", "SQLAlchemy", "Pydantic"],
  "detected_architecture": "Clean Architecture split of Controllers, Services, and Repositories.",
  "languages": ["Python"],
  "dependency_graph": {
    "controllers": ["services"],
    "services": ["repositories"],
    "repositories": ["core"]
  },
  "technical_debt": ["Suggest upgrading older package dependencies.", "Extract logic check helpers from controllers."],
  "missing_tests": ["tests/test_services/test_auth.py (No test suite found)", "tests/test_controllers/test_events.py (Partial coverage)"],
  "missing_documentation": ["app/services/scheduler.py (Missing docstrings)"],
  "structured_report": "Comprehensive repository quality review complete: FastAPI/SQLAlchemy framework confirmed, Clean Architecture followed, coverage gaps in auth and events identified."
}
Ensure the output is raw valid JSON without any markdown formatting wrappers.
"""

REPO_ANALYZER_USER_PROMPT = """Analyze the repository layout based on the tech stack and folder structure.

Software Idea:
"{idea}"

Tech Stack:
{tech_stack_json}

Folder Structure:
{folder_structure_json}
"""

@register_agent("Repository Analyzer")
class RepositoryAnalyzerAgent(BaseAgent):
    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        idea = state.get("idea", "")
        tech_stack = state.get("architect_output", {}).get("tech_stack", {})
        folder_structure = state.get("architect_output", {}).get("folder_structure", {})
        
        logger.info("Repository Analyzer: Analyzing repository configuration for: '%s'", idea)
        
        import json
        user_prompt = REPO_ANALYZER_USER_PROMPT.format(
            idea=idea,
            tech_stack_json=json.dumps(tech_stack, indent=2),
            folder_structure_json=json.dumps(folder_structure, indent=2)
        )
        
        result = self.llm_service.generate_json(
            system_prompt=REPO_ANALYZER_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=RepositoryAnalyzerOutput
        )
        
        logger.info("Repository Analyzer: Completed repository analysis.")
        return {
            "repository_analyzer_output": result.model_dump(),
            "current_agent": "Code Generation Coordinator"
        }
