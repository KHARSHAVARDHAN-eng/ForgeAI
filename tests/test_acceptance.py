from forgeai.workflows.execution_flow import run_engineering_workflow
from forgeai.models.agent_state import FullEngineeringPlan

def test_acceptance_college_event_platform():
    """
    Acceptance Test:
    Input: "Build a College Event Management Platform"
    Verify:
      CEO completes.
      PM completes.
      Architect completes.
      Planner completes.
      Engineering plan generated successfully with all requested deliverables.
    """
    idea = "Build a College Event Management Platform"
    
    # Run the workflow
    plan = run_engineering_workflow(idea, repo_mode="memory")
    
    # Verify plan type and overall success
    assert isinstance(plan, FullEngineeringPlan)
    assert plan.idea == idea
    
    # Verify CEO completed deliverables
    assert plan.product_vision is not None
    assert plan.product_vision.title != ""
    assert plan.product_vision.vision_statement != ""
    assert len(plan.product_vision.target_audience) > 0
    assert plan.product_vision.value_proposition != ""
    assert len(plan.product_vision.success_metrics) > 0
    
    # Verify PM completed deliverables
    assert plan.requirements is not None
    assert len(plan.requirements.functional) > 0
    assert len(plan.requirements.non_functional) > 0
    assert len(plan.personas) > 0
    assert len(plan.user_stories) > 0
    assert len(plan.epics) > 0
    
    # Verify Architect completed deliverables
    assert plan.tech_stack is not None
    assert plan.tech_stack.frontend != ""
    assert plan.tech_stack.backend != ""
    assert plan.tech_stack.database != ""
    assert plan.tech_stack.cache != ""
    assert plan.tech_stack.infrastructure != ""
    assert len(plan.tech_stack.dev_tools) > 0
    
    assert plan.architecture_proposal is not None
    assert len(plan.architecture_proposal.patterns) > 0
    assert len(plan.architecture_proposal.components) > 0
    assert plan.architecture_proposal.flow_description != ""
    
    assert plan.database_proposal is not None
    assert len(plan.database_proposal.tables) > 0
    assert plan.database_proposal.schema_diagram != ""
    
    assert plan.api_proposal is not None
    assert len(plan.api_proposal.endpoints) > 0
    assert plan.api_proposal.error_handling != ""
    
    assert plan.folder_structure is not None
    assert plan.folder_structure.tree != ""
    assert plan.folder_structure.explanation != ""
    
    # Verify Task Planner completed deliverables
    assert plan.sprint_backlog is not None
    assert len(plan.sprint_backlog.sprints) > 0
    
    assert plan.development_roadmap is not None
    assert len(plan.development_roadmap.milestones) > 0
    assert len(plan.development_roadmap.phases) > 0
    assert plan.development_roadmap.timeline != ""
    
    assert plan.risks_and_assumptions is not None
    assert len(plan.risks_and_assumptions.risks) > 0
    assert len(plan.risks_and_assumptions.assumptions) > 0
    
    # Final check: Validate formatting of user stories & epics
    for story in plan.user_stories:
        assert story.id != ""
        assert story.title != ""
        assert "as a" in story.narrative.lower() or "as an" in story.narrative.lower()
        assert "i want" in story.narrative.lower()
        assert "so that" in story.narrative.lower()
        assert len(story.acceptance_criteria) > 0
        
    for epic in plan.epics:
        assert epic.id != ""
        assert epic.title != ""
        assert epic.description != ""
        assert len(epic.user_stories) > 0

    # Verify Backend Engineer completes
    assert plan.backend_plan is not None
    assert plan.backend_plan.backend_implementation_plan != ""
    assert len(plan.backend_plan.endpoint_implementation_order) > 0
    assert len(plan.backend_plan.database_implementation_order) > 0
    assert plan.backend_plan.engineering_effort_estimate != ""

    # Verify Frontend Engineer completes
    assert plan.frontend_plan is not None
    assert plan.frontend_plan.frontend_implementation_strategy != ""
    assert plan.frontend_plan.component_hierarchy != ""
    assert len(plan.frontend_plan.routing_plan) > 0
    assert plan.frontend_plan.state_management_proposal != ""
    assert len(plan.frontend_plan.ui_implementation_roadmap) > 0

    # Verify QA Engineer completes
    assert plan.qa_plan is not None
    assert plan.qa_plan.test_strategy != ""
    assert len(plan.qa_plan.unit_test_plan) > 0
    assert len(plan.qa_plan.integration_test_plan) > 0
    assert len(plan.qa_plan.e2e_test_plan) > 0
    assert len(plan.qa_plan.edge_cases) > 0
    assert len(plan.qa_plan.regression_checklist) > 0

    # Verify Code Review completes
    assert plan.review_report is not None
    assert len(plan.review_report.architecture_violations) > 0
    assert len(plan.review_report.solid_violations) > 0
    assert len(plan.review_report.scalability_concerns) > 0
    assert len(plan.review_report.security_concerns) > 0
    assert len(plan.review_report.maintainability_concerns) > 0
    assert len(plan.review_report.missing_abstractions) > 0
    assert plan.review_report.general_summary != ""

    # Verify Documentation completes
    assert plan.documentation_plan is not None
    assert plan.documentation_plan.api_documentation_plan != ""
    assert plan.documentation_plan.module_documentation_plan != ""
    assert len(plan.documentation_plan.readme_improvements) > 0
    assert len(plan.documentation_plan.developer_onboarding_checklist) > 0
    assert len(plan.documentation_plan.coding_guidelines) > 0

    # Verify Backend Developer completes
    assert plan.backend_dev_plan is not None
    assert len(plan.backend_dev_plan.implementation_tasks) > 0
    assert len(plan.backend_dev_plan.implementation_order) > 0
    assert plan.backend_dev_plan.project_structure != ""
    assert len(plan.backend_dev_plan.api_roadmap) > 0

    # Verify Frontend Developer completes
    assert plan.frontend_dev_plan is not None
    assert len(plan.frontend_dev_plan.implementation_tasks) > 0
    assert len(plan.frontend_dev_plan.ui_roadmap) > 0
    assert len(plan.frontend_dev_plan.component_order) > 0

    # Verify DevOps Planner completes
    assert plan.devops_plan is not None
    assert plan.devops_plan.docker_strategy != ""
    assert plan.devops_plan.environment_management != ""
    assert plan.devops_plan.secrets_management != ""
    assert plan.devops_plan.infrastructure_requirements != ""
    assert plan.devops_plan.ci_strategy != ""
    assert plan.devops_plan.deployment_strategy != ""

    # Verify Git Strategist completes
    assert plan.git_strategy_plan is not None
    assert plan.git_strategy_plan.branching_strategy != ""
    assert len(plan.git_strategy_plan.commit_plan) > 0
    assert len(plan.git_strategy_plan.pr_sequence) > 0
    assert plan.git_strategy_plan.merge_strategy != ""
    assert plan.git_strategy_plan.release_strategy != ""
    assert plan.git_strategy_plan.versioning_strategy != ""

    # Verify Static Analysis completes
    assert plan.static_analysis_plan is not None
    assert plan.static_analysis_plan.ruff_plan != ""
    assert plan.static_analysis_plan.mypy_plan != ""
    assert len(plan.static_analysis_plan.security_scanning) > 0
    assert len(plan.static_analysis_plan.dependency_scanning) > 0
    assert len(plan.static_analysis_plan.code_quality_gates) > 0

    # Verify memory decisions and performance metrics were saved
    from forgeai.services.di import container
    repo = container.get_active_repository(mode="memory")
    
    # Decisions (saved by CEO, PM, Architect, Planner)
    assert len(repo.get_org_decisions(idea, "vision")) > 0
    assert len(repo.get_org_decisions(idea, "sprint")) > 0
    assert len(repo.get_org_decisions(idea, "architecture")) > 0
    assert len(repo.get_org_decisions(idea, "roadmap")) > 0
    
    # Metrics (saved for 14 nodes + 1 overall workflow)
    metrics = repo.get_execution_metrics(idea)
    assert len(metrics) > 0
    
    # Check that there is a Workflow metric log
    workflow_metrics = [m for m in metrics if m.get("agent") == "Workflow"]
    assert len(workflow_metrics) == 1
    assert workflow_metrics[0]["total_tokens"] > 0
    assert workflow_metrics[0]["estimated_api_cost"] > 0.0

    print("Acceptance Test passed successfully!")
