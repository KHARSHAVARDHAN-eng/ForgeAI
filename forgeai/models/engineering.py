from typing import List, Dict
from pydantic import BaseModel, Field

class BackendPlan(BaseModel):
    backend_implementation_plan: str = Field(description="High-level description of backend implementation strategy.")
    endpoint_implementation_order: List[str] = Field(default_factory=list, description="Ordered sequence of API endpoints to implement.")
    database_implementation_order: List[str] = Field(default_factory=list, description="Ordered sequence of DB tables or migrations to implement.")
    engineering_effort_estimate: str = Field(description="Estimated effort (e.g., hours, story points) for backend engineering tasks.")
    
    # Phase 3 Additions
    repository_structure: str = Field(default="", description="Proposed repository directory tree structure layout.")
    service_layer_proposal: str = Field(default="", description="Specification of domain services logic layer components.")
    api_layer_proposal: str = Field(default="", description="Definition of API controllers routes routing models.")
    domain_layer_proposal: str = Field(default="", description="Entity aggregates domain models definitions.")
    infrastructure_layer_proposal: str = Field(default="", description="External system adapters (DB connection, SMTP, payment gateways).")
    dependency_graph: Dict[str, List[str]] = Field(default_factory=dict, description="Directed relations mapping backend components dependencies.")
    database_migration_order: List[str] = Field(default_factory=list, description="Ordered schema migrations step execution chain.")
    estimated_development_time: str = Field(default="", description="Chronological estimate overview.")
    engineering_risks: List[str] = Field(default_factory=list, description="Identified technical implementation risks.")
    engineering_complexity: str = Field(default="", description="Estimated backend implementation complexity level.")


class FrontendPlan(BaseModel):
    frontend_implementation_strategy: str = Field(description="High-level strategy of frontend build (e.g., CSS setup, mock data integrations).")
    component_hierarchy: str = Field(description="Textual tree showing UI components (e.g., Layout -> Dashboard -> EventCard).")
    routing_plan: List[str] = Field(default_factory=list, description="Frontend router path definitions.")
    state_management_proposal: str = Field(description="Strategy for frontend state management (e.g. context, redux, Zustand).")
    ui_implementation_roadmap: List[str] = Field(default_factory=list, description="Sequenced roadmap for UI screens implementation.")
    
    # Phase 3 Additions
    design_system_proposal: str = Field(default="", description="Colors typography component design tokens framework.")
    accessibility_compliance_strategy: str = Field(default="", description="WCAG access compliance, Aria label directives.")
    responsive_strategy: str = Field(default="", description="Layout sizing breakpoints rules (desktop mobile tables fluid grids).")
    performance_strategy: str = Field(default="", description="Bundle splitting asset optimization lazy loading query caching.")
    folder_structure_proposal: str = Field(default="", description="Clean frontend layout scoping tree directories structure.")


class QAPlan(BaseModel):
    test_strategy: str = Field(description="Overall test methodology (manual, automated, load testing).")
    unit_test_plan: List[str] = Field(default_factory=list, description="Unit test coverage specifications.")
    integration_test_plan: List[str] = Field(default_factory=list, description="Component integration testing objectives.")
    e2e_test_plan: List[str] = Field(default_factory=list, description="End-to-End user flow test descriptions.")
    edge_cases: List[str] = Field(default_factory=list, description="Potential boundary scenarios to validate.")
    regression_checklist: List[str] = Field(default_factory=list, description="A checklists run before deployments.")
    
    # Phase 3 Additions
    contract_testing_plan: List[str] = Field(default_factory=list, description="API payload schemas consumer/provider contract verification checklists.")
    regression_testing_plan: List[str] = Field(default_factory=list, description="Extended regression test paths.")
    security_testing_plan: List[str] = Field(default_factory=list, description="Vulnerability scanner execution list.")
    performance_testing_plan: List[str] = Field(default_factory=list, description="Benchmark stress load capacity goals.")
    mutation_testing_plan: List[str] = Field(default_factory=list, description="Failure injected mutation test guides.")
    property_based_testing_plan: List[str] = Field(default_factory=list, description="Hypothesis test verification parameters.")


class ReviewReport(BaseModel):
    architecture_violations: List[str] = Field(default_factory=list, description="Potential violations of clean architecture layers or folder scoping.")
    solid_violations: List[str] = Field(default_factory=list, description="SOLID principle concerns (e.g., Single Responsibility issues).")
    scalability_concerns: List[str] = Field(default_factory=list, description="Identified bottlenecks (caching gaps, N+1 queries).")
    security_concerns: List[str] = Field(default_factory=list, description="Vulnerabilities (auth, input validation, SQL injection risk).")
    maintainability_concerns: List[str] = Field(default_factory=list, description="Refactoring proposals, code complexity alerts.")
    missing_abstractions: List[str] = Field(default_factory=list, description="Interfaces or wrappers that should be added.")
    general_summary: str = Field(description="Overall code design health summary.")
    
    # Phase 3 Additions
    performance_concerns: List[str] = Field(default_factory=list, description="CPU/memory optimization risks, slow operations.")
    dependency_risks: List[str] = Field(default_factory=list, description="Third-party vulnerabilities or bloat dependencies.")
    technical_debt_concerns: List[str] = Field(default_factory=list, description="Identified legacy design flaws needing refactoring.")
    api_design_reviews: List[str] = Field(default_factory=list, description="Rest API structure reviews endpoints formats queries.")
    database_design_reviews: List[str] = Field(default_factory=list, description="Relational integrity indexes checks db architecture.")


class DocumentationPlan(BaseModel):
    api_documentation_plan: str = Field(description="Strategy for API endpoints exposure (e.g., OpenAPI, Swagger).")
    module_documentation_plan: str = Field(description="Documentation specifications for core service libraries.")
    readme_improvements: List[str] = Field(default_factory=list, description="Proposed updates to default documentation readme.")
    developer_onboarding_checklist: List[str] = Field(default_factory=list, description="Steps for new engineers to boot the workspace.")
    coding_guidelines: List[str] = Field(default_factory=list, description="Style guides, linting rules, formatting specifications.")


# --- Phase 3 New Agent Models ---

class BackendDeveloperPlan(BaseModel):
    implementation_tasks: List[str] = Field(default_factory=list, description="Detailed backend development ticket sequences.")
    implementation_order: List[str] = Field(default_factory=list, description="Step-by-step code assembly queue.")
    project_structure: str = Field(description="Visual folders tree showing files location for backend.")
    api_roadmap: List[str] = Field(default_factory=list, description="Phased timeline of backend API endpoint delivery.")


class FrontendDeveloperPlan(BaseModel):
    implementation_tasks: List[str] = Field(default_factory=list, description="Detailed frontend component tickets list.")
    ui_roadmap: List[str] = Field(default_factory=list, description="Visual milestones sequence of UI deliveries.")
    component_order: List[str] = Field(default_factory=list, description="Assembly queue sequence of UI layout modules.")


class DevOpsPlan(BaseModel):
    docker_strategy: str = Field(description="Docker configuration layout and multi-stage build design.")
    environment_management: str = Field(description="Configurations split (development, staging, production).")
    secrets_management: str = Field(description="Secrets vault lookup parameters and API credentials environment injection.")
    infrastructure_requirements: str = Field(description="Resources provisioning requirements details.")
    ci_strategy: str = Field(description="Continuous Integration automation pipeline strategy (linting testing compilation).")
    deployment_strategy: str = Field(description="Deployment method (rolling updates blue-green canary).")


class GitStrategyPlan(BaseModel):
    branching_strategy: str = Field(description="Core branch flow strategy (GitFlow, trunk-based, branch-per-feature).")
    commit_plan: List[str] = Field(default_factory=list, description="Commit message specifications formatting (Conventional Commits).")
    pr_sequence: List[str] = Field(default_factory=list, description="Order of Pull Request merges for implementation.")
    merge_strategy: str = Field(description="Merge rules (squash merge, fast-forward, rebase).")
    release_strategy: str = Field(description="Release cycles tags version management (Semantic Versioning).")
    versioning_strategy: str = Field(description="Version progression increments rules.")


class StaticAnalysisPlan(BaseModel):
    ruff_plan: str = Field(description="Ruff formatting and lint rules specification.")
    mypy_plan: str = Field(description="Mypy static type checking configuration and strictness gates.")
    security_scanning: List[str] = Field(default_factory=list, description="SAST tool configurations.")
    dependency_scanning: List[str] = Field(default_factory=list, description="Dependency vulnerabilities auditing checks setup.")
    code_quality_gates: List[str] = Field(default_factory=list, description="Metric thresholds gates (coverage, complexity index).")


# --- Phase 4 New Agent Models ---

class RepositoryAnalyzerPlan(BaseModel):
    detected_frameworks: List[str] = Field(default_factory=list, description="Detected repository frameworks.")
    detected_architecture: str = Field(description="Detected pattern or layout architecture.")
    languages: List[str] = Field(default_factory=list, description="Detected source code languages.")
    dependency_graph: Dict[str, List[str]] = Field(default_factory=dict, description="Visualised dependencies graph.")
    technical_debt: List[str] = Field(default_factory=list, description="Identified tech debt concerns list.")
    missing_tests: List[str] = Field(default_factory=list, description="Files lacking adequate tests suites.")
    missing_documentation: List[str] = Field(default_factory=list, description="Code modules requiring document outlines.")
    structured_report: str = Field(description="Structured repo report summary text.")


class CodeGenerationCoordinatorPlan(BaseModel):
    implementation_sequence: List[str] = Field(default_factory=list, description="Logical step implementation list.")
    development_order: List[str] = Field(default_factory=list, description="Developer routing component sequences.")
    effort_estimation: str = Field(description="Detailed development load sizing.")
    coordination_notes: str = Field(default="", description="Technical integration setup remarks.")


class TestExecutionPlan(BaseModel):
    unit_tests_plan: List[str] = Field(default_factory=list, description="Specific tests targets for unit coverage.")
    integration_tests_plan: List[str] = Field(default_factory=list, description="Key components integration tests list.")
    acceptance_tests_plan: List[str] = Field(default_factory=list, description="Acceptance tests flow configurations.")
    coverage_goals: Dict[str, float] = Field(default_factory=dict, description="Calculated coverage thresholds requirements.")
    regression_strategy: List[str] = Field(default_factory=list, description="Regression testing procedures.")


class ReleasePlan(BaseModel):
    semantic_version: str = Field(description="Target SemVer value.")
    changelog: str = Field(description="Generated releases features log description.")
    release_checklist: List[str] = Field(default_factory=list, description="Pre-deployment validation checkboxes.")
    rollback_strategy: str = Field(description="Reversion procedures guidelines.")
    deployment_checklist: List[str] = Field(default_factory=list, description="Live deployment step sequences.")
