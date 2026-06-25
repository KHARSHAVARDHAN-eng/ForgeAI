from typing import List
from pydantic import BaseModel, Field
from forgeai.models.planning import ProductVision, UserPersona, UserStory, Epic, Requirements, SprintBacklog
from forgeai.models.tech_proposal import TechStack, ArchitectureProposal, DatabaseProposal, APIProposal, FolderStructure, DevelopmentRoadmap, RisksAndAssumptions
from forgeai.models.engineering import (
    BackendPlan, FrontendPlan, QAPlan, ReviewReport, DocumentationPlan,
    BackendDeveloperPlan, FrontendDeveloperPlan, DevOpsPlan, GitStrategyPlan, StaticAnalysisPlan,
    RepositoryAnalyzerPlan, CodeGenerationCoordinatorPlan, TestExecutionPlan, ReleasePlan
)

class CEOOutput(BaseModel):
    product_vision: ProductVision = Field(description="The generated product vision.")
    development_roadmap: DevelopmentRoadmap = Field(description="High-level roadmap and timeline.")

class PMOutput(BaseModel):
    requirements: Requirements = Field(description="Functional and non-functional requirements.")
    personas: List[UserPersona] = Field(default_factory=list, description="User personas.")
    user_stories: List[UserStory] = Field(default_factory=list, description="User stories.")
    epics: List[Epic] = Field(default_factory=list, description="Epics.")
    sprint_backlog: SprintBacklog = Field(description="Draft sprint backlog.")
    assumptions: List[str] = Field(default_factory=list, description="Key product assumptions.")

class ArchitectOutput(BaseModel):
    tech_stack: TechStack = Field(description="Recommended tech stack.")
    architecture_proposal: ArchitectureProposal = Field(description="Architecture structure and request flows.")
    database_proposal: DatabaseProposal = Field(description="Database schemas and ER diagrams.")
    api_proposal: APIProposal = Field(description="REST API specifications.")
    folder_structure: FolderStructure = Field(description="Directory layout.")

class PlannerOutput(BaseModel):
    refined_backlog: SprintBacklog = Field(description="Refined and sequenced sprint backlog.")
    final_roadmap: DevelopmentRoadmap = Field(description="Chronological project roadmap and milestones.")
    risks_and_assumptions: RisksAndAssumptions = Field(description="Analyzed risks, mitigations, and assumptions.")

# --- Phase 2 Node Output Wrappers ---

class BackendOutput(BaseModel):
    backend_plan: BackendPlan = Field(description="The backend implementation plan.")

class FrontendOutput(BaseModel):
    frontend_plan: FrontendPlan = Field(description="The frontend implementation strategy.")

class QAOutput(BaseModel):
    qa_plan: QAPlan = Field(description="The QA testing plan.")

class ReviewerOutput(BaseModel):
    review_report: ReviewReport = Field(description="The code review report.")

class DocOutput(BaseModel):
    documentation_plan: DocumentationPlan = Field(description="The documentation strategy and guidelines.")

# --- Phase 3 Node Output Wrappers ---

class BackendDevOutput(BaseModel):
    backend_dev_plan: BackendDeveloperPlan = Field(description="The backend developer implementation task details.")

class FrontendDevOutput(BaseModel):
    frontend_dev_plan: FrontendDeveloperPlan = Field(description="The frontend developer implementation task details.")

class DevOpsOutput(BaseModel):
    devops_plan: DevOpsPlan = Field(description="The DevOps infrastructure and integration plan.")

class GitStrategyOutput(BaseModel):
    git_strategy_plan: GitStrategyPlan = Field(description="The Git branching and release strategy plan.")

class StaticAnalysisOutput(BaseModel):
    static_analysis_plan: StaticAnalysisPlan = Field(description="The static analysis and formatting quality gate plan.")


# --- Phase 4 Node Output Wrappers ---

class RepositoryAnalyzerOutput(BaseModel):
    repository_analyzer_plan: RepositoryAnalyzerPlan = Field(description="The repository analyzer analysis report.")

class CodeGenerationCoordinatorOutput(BaseModel):
    code_generation_coordinator_plan: CodeGenerationCoordinatorPlan = Field(description="The code generation coordinator execution order.")

class TestExecutionOutput(BaseModel):
    test_execution_plan: TestExecutionPlan = Field(description="The test execution plan.")

class ReleasePlanningOutput(BaseModel):
    release_plan: ReleasePlan = Field(description="The release planning details.")


class FullEngineeringPlan(BaseModel):
    idea: str = Field(description="The starting software idea.")
    product_vision: ProductVision
    requirements: Requirements
    personas: List[UserPersona]
    user_stories: List[UserStory]
    epics: List[Epic]
    sprint_backlog: SprintBacklog
    tech_stack: TechStack
    architecture_proposal: ArchitectureProposal
    database_proposal: DatabaseProposal
    api_proposal: APIProposal
    folder_structure: FolderStructure
    development_roadmap: DevelopmentRoadmap
    risks_and_assumptions: RisksAndAssumptions
    
    # Phase 2 Additions
    backend_plan: BackendPlan = Field(description="Backend implementation plan and estimates.")
    frontend_plan: FrontendPlan = Field(description="Frontend architecture layouts and roadmaps.")
    qa_plan: QAPlan = Field(description="QA test cases and checklist plans.")
    review_report: ReviewReport = Field(description="Static-design architecture code review report.")
    documentation_plan: DocumentationPlan = Field(description="API, module documentation, and onboarding guide.")

    # Phase 3 Additions
    backend_dev_plan: BackendDeveloperPlan = Field(description="Backend implementation tasks and orders.")
    frontend_dev_plan: FrontendDeveloperPlan = Field(description="Frontend component roadmaps and rendering queues.")
    devops_plan: DevOpsPlan = Field(description="Infrastructure, CI, and environment setups plan.")
    git_strategy_plan: GitStrategyPlan = Field(description="Git commits structure, branching, and release plans.")
    static_analysis_plan: StaticAnalysisPlan = Field(description="Static type check rules, linters, and quality gates.")

    # Phase 4 Additions
    repository_analyzer_plan: RepositoryAnalyzerPlan = Field(description="Repository analyzer report.")
    code_generation_coordinator_plan: CodeGenerationCoordinatorPlan = Field(description="Code generation coordinator plan.")
    test_execution_plan: TestExecutionPlan = Field(description="Test execution plan.")
    release_plan: ReleasePlan = Field(description="Release plan.")
