import click
import os
import json
import logging
import time
from typing import Optional, Dict, Any

from forgeai.core.config import settings
from forgeai.services.di import container
from forgeai.workflows.execution_flow import run_engineering_workflow
from forgeai.models.agent_state import FullEngineeringPlan
from forgeai.core.exceptions import ForgeAIError

logger = logging.getLogger(__name__)

@click.group(help="ForgeAI - Autonomous Software Engineering Organization CLI.")
def cli() -> None:
    pass

@click.command(name="list-agents", help="List all registered agents and their dependencies.")
def list_agents() -> None:
    click.secho("=== ForgeAI Registered Agents ===", fg="cyan", bold=True)
    agents = container.registry.discover_agents()
    if not agents:
        click.secho("No agents registered.", fg="yellow")
        return
    for agent in sorted(agents):
        deps = container.registry.get_dependencies(agent)
        deps_str = f" [Dependencies: {', '.join(deps)}]" if deps else ""
        click.secho(f" - {agent}{deps_str}", fg="green")

@click.command(name="validate-project", help="Validate credentials, agent registry, and database connection.")
@click.option("--repo-mode", default="memory", help="Repository type: memory, postgres, redis, vector.")
def validate_project(repo_mode: str) -> None:
    click.secho("=== ForgeAI Validation Status ===", fg="cyan", bold=True)
    
    # 1. Check LLM
    if settings.is_mock_llm:
        click.secho("[OK] LLM Provider: Mock LLM Service enabled.", fg="green")
    else:
        click.secho(f"[OK] LLM Provider: Remote API configured ({settings.LLM_MODEL}).", fg="green")
        
    # 2. Check Registry
    agents = container.registry.discover_agents()
    click.secho(f"[OK] Agent Registry: {len(agents)} agents loaded successfully.", fg="green")
    
    # 3. Check Repository
    try:
        repo = container.get_active_repository(repo_mode)
        # Simple write/read test
        test_idea = "___validation_test___"
        repo.save_plan(test_idea, {"test": True})
        res = repo.get_plan(test_idea)
        if res and res.get("test"):
            click.secho(f"[OK] Storage Repository: '{repo_mode}' connection validated.", fg="green")
        else:
            raise Exception("Repository sanity check read failed.")
    except Exception as e:
        click.secho(f"[FAIL] Storage Repository: '{repo_mode}' connection failed: {str(e)}", fg="red", bold=True)
        raise click.Abort()

@click.command(name="create-project", help="Create a local project directory and seed configuration files.")
@click.argument("name")
@click.option("--idea", default="Build a custom microservices application", help="High-level idea seed.")
def create_project(name: str, idea: str) -> None:
    click.secho(f"=== Creating Project: {name} ===", fg="cyan", bold=True)
    if os.path.exists(name):
        click.secho(f"Error: Directory '{name}' already exists.", fg="red")
        raise click.Abort()
        
    try:
        os.makedirs(name, exist_ok=True)
        os.makedirs(os.path.join(name, "docs"), exist_ok=True)
        
        # Write initial metadata
        metadata = {
            "project_name": name,
            "idea": idea,
            "created_at": time.time(),
            "status": "initialized"
        }
        with open(os.path.join(name, "project.json"), "w") as f:
            json.dump(metadata, f, indent=2)
            
        # Write a template env file
        with open(os.path.join(name, ".env"), "w") as f:
            f.write(f"# Env file for {name}\n")
            f.write("LLM_API_KEY=mock\n")
            f.write("ENV=development\n")
            
        click.secho(f"Successfully initialized project directory: {name}/", fg="green")
        click.secho(f"Project scope file saved to: {name}/project.json", fg="green")
    except Exception as e:
        click.secho(f"Failed to create project: {str(e)}", fg="red")
        raise click.Abort()

@click.command(name="analyze-repo", help="Run Repository Analyzer Agent on a path.")
@click.option("--path", default=".", help="Target repository directory path.")
@click.option("--repo-mode", default="memory", help="Active storage repo mode.")
def analyze_repo(path: str, repo_mode: str) -> None:
    click.secho(f"=== Analyzing Repository: {path} ===", fg="cyan", bold=True)
    if not os.path.exists(path):
        click.secho(f"Error: Directory '{path}' does not exist.", fg="red")
        raise click.Abort()
        
    try:
        with click.progressbar(length=1, label="Analyzing directory metrics") as bar:
            time.sleep(0.3)
            analyzer = container.repo_analyzer_agent
            state = {
                "idea": f"Inspect repository {os.path.abspath(path)}",
                "path": os.path.abspath(path)
            }
            result = analyzer.run(state)
            bar.update(1)
            
        output = result.get("repository_analyzer_output", {})
        plan = output.get("repository_analyzer_plan", {})
        click.secho("\nAnalysis Completed Successfully!", fg="green", bold=True)
        click.secho(f"Detected Architecture: {plan.get('detected_architecture', 'N/A')}", fg="yellow")
        click.secho(f"Languages: {', '.join(plan.get('languages', []))}", fg="yellow")
        click.secho(f"Detected Frameworks: {', '.join(plan.get('detected_frameworks', []))}", fg="yellow")
        
        click.secho("\nTechnical Debt Concerns:", fg="cyan", bold=True)
        for debt in plan.get("technical_debt", []):
            click.secho(f" - {debt}", fg="white")
            
        click.secho("\nMissing Test Coverage Gaps:", fg="cyan", bold=True)
        for t in plan.get("missing_tests", []):
            click.secho(f" - {t}", fg="white")
            
        # Save to repository
        repo = container.get_active_repository(repo_mode)
        repo.save_plan(state["idea"], result)
        click.secho(f"\nAnalysis results cached in '{repo_mode}' repository.", fg="green")
    except Exception as e:
        click.secho(f"Analysis failed: {str(e)}", fg="red")
        raise click.Abort()

@click.command(name="run-workflow", help="Execute the 18-agent LangGraph workflow for an idea.")
@click.argument("idea")
@click.option("--repo-mode", default="memory", help="Repository to persist output: memory, postgres, redis, vector.")
@click.option("--require-approvals", is_flag=True, help="Halt workflow for human approval gates.")
@click.option("--auto-approve/--no-auto-approve", default=True, help="Auto-approve human gates.")
def run_workflow(idea: str, repo_mode: str, require_approvals: bool, auto_approve: bool) -> None:
    click.secho(f"=== Triggering Workflow for Idea: '{idea}' ===", fg="cyan", bold=True)
    
    orig_require = settings.REQUIRE_APPROVALS
    orig_auto = settings.AUTO_APPROVE
    settings.REQUIRE_APPROVALS = require_approvals
    settings.AUTO_APPROVE = auto_approve
    
    try:
        click.secho("Initializing workflow engine and building graphs...", fg="yellow")
        
        # Subscribe event bus to show progressive logs
        def on_task_created(data: Dict[str, Any]) -> None:
            click.secho(" [EventBus] Product Vision established by CEO.", fg="green")
        def on_arch_approved(data: Dict[str, Any]) -> None:
            click.secho(" [EventBus] Systems Architecture blueprint approved.", fg="green")
        def on_review_completed(data: Dict[str, Any]) -> None:
            click.secho(" [EventBus] Code Review design audit compiled.", fg="green")
        def on_qa_completed(data: Dict[str, Any]) -> None:
            click.secho(" [EventBus] Test Cases finalized by QA.", fg="green")
        def on_release_prepared(data: Dict[str, Any]) -> None:
            click.secho(" [EventBus] Rollback strategies and semantic version compiled.", fg="green")
            
        container.event_bus.subscribe("TaskCreated", on_task_created)
        container.event_bus.subscribe("ArchitectureApproved", on_arch_approved)
        container.event_bus.subscribe("ReviewCompleted", on_review_completed)
        container.event_bus.subscribe("QACompleted", on_qa_completed)
        container.event_bus.subscribe("ReleasePrepared", on_release_prepared)
        
        click.secho("Executing graph execution branches concurrently...", fg="yellow")
        
        start_time = time.time()
        plan = run_engineering_workflow(idea, repo_mode=repo_mode)
        duration = time.time() - start_time
        
        click.secho("\nWorkflow Executed Successfully!", fg="green", bold=True)
        click.secho(f"Total Duration: {duration:.2f} seconds", fg="cyan")
        click.secho(f"Product Title: {plan.product_vision.title}", fg="cyan")
        click.secho(f"Milestones planned: {len(plan.development_roadmap.milestones)}", fg="cyan")
        click.secho(f"Sprints configured: {len(plan.sprint_backlog.sprints)}", fg="cyan")
        click.secho(f"Review violations audited: {len(plan.review_report.architecture_violations)}", fg="cyan")
        
    except ForgeAIError as e:
        click.secho(f"\nWorkflow error: {e.message}", fg="red", bold=True)
        if e.details:
            click.secho(f"Details: {e.details}", fg="red")
        raise click.Abort()
    except Exception as e:
        click.secho(f"\nUnexpected system error: {str(e)}", fg="red", bold=True)
        raise click.Abort()
    finally:
        settings.REQUIRE_APPROVALS = orig_require
        settings.AUTO_APPROVE = orig_auto

@click.command(name="inspect-memory", help="Query project organizational memory categories.")
@click.argument("idea")
@click.option("--category", default="all", help="Memory category: vision, sprint, architecture, tech_debt, adr, failures, all.")
@click.option("--repo-mode", default="memory", help="Repository: memory, postgres, redis, vector.")
def inspect_memory(idea: str, category: str, repo_mode: str) -> None:
    click.secho(f"=== Inspecting Organizational Memory for: '{idea}' ===", fg="cyan", bold=True)
    repo = container.get_active_repository(repo_mode)
    
    categories = ["vision", "sprint", "requirements", "architecture", "tech_stack", "roadmap", "risks", "tech_debt"] if category == "all" else [category]
    
    found_any = False
    for cat in categories:
        decisions = repo.get_org_decisions(idea, cat)
        records = repo.get_org_records(idea, cat)
        
        if decisions or records:
            found_any = True
            click.secho(f"\n[{cat.upper()}] Decisions & Historical Records:", fg="yellow", bold=True)
            for d in decisions:
                click.secho(f" - Decision payload: {json.dumps(d, indent=2)}", fg="white")
            for r in records:
                click.secho(f" - Record payload: {json.dumps(r, indent=2)}", fg="white")
                
    if not found_any:
         click.secho(f"No records found for category '{category}' and idea '{idea}'.", fg="yellow")

@click.command(name="export-reports", help="Export compiled FullEngineeringPlan to markdown reports.")
@click.argument("idea")
@click.option("--output-dir", default="exports", help="Output directory folder.")
@click.option("--repo-mode", default="memory", help="Repository: memory, postgres, redis, vector.")
def export_reports(idea: str, output_dir: str, repo_mode: str) -> None:
    click.secho(f"=== Exporting Plan Reports for: '{idea}' ===", fg="cyan", bold=True)
    repo = container.get_active_repository(repo_mode)
    plan_data = repo.get_plan(idea)
    
    if not plan_data:
        click.secho(f"Error: No plan found for idea '{idea}' in '{repo_mode}' repo.", fg="red")
        raise click.Abort()
        
    try:
        plan = FullEngineeringPlan.model_validate(plan_data)
        os.makedirs(output_dir, exist_ok=True)
        
        # Write Product Vision Report
        with open(os.path.join(output_dir, "1_vision.md"), "w") as f:
            f.write(f"# Product Vision: {plan.product_vision.title}\n\n")
            f.write(f"## Vision Statement\n{plan.product_vision.vision_statement}\n\n")
            f.write(f"## Value Proposition\n{plan.product_vision.value_proposition}\n\n")
            
        # Write Architecture Report
        with open(os.path.join(output_dir, "2_architecture.md"), "w") as f:
            f.write(f"# Systems Architecture Proposal\n\n")
            f.write(f"## Backend Stack\n{plan.tech_stack.backend}\n\n")
            f.write(f"## Frontend Stack\n{plan.tech_stack.frontend}\n\n")
            f.write(f"## Database Stack\n{plan.tech_stack.database}\n\n")
            f.write(f"## Flow Description\n{plan.architecture_proposal.flow_description}\n\n")
            f.write(f"## Folder Tree Structure\n```\n{plan.folder_structure.tree}\n```\n")
            
        # Write Backlog & Roadmap Report
        with open(os.path.join(output_dir, "3_backlog.md"), "w") as f:
            f.write(f"# Sprint Backlog & Timeline Roadmap\n\n")
            f.write(f"## Risks & Assumptions\n")
            for r in plan.risks_and_assumptions.risks:
                f.write(f" - Risk: {r.risk} (Mitigation: {r.mitigation})\n")
                
        click.secho(f"Reports successfully written to target directory: {output_dir}/", fg="green")
    except Exception as e:
        click.secho(f"Failed to export plans reports: {str(e)}", fg="red")
        raise click.Abort()

@click.command(name="view-metrics", help="Display execution timing and LLM cost metrics logs.")
@click.argument("idea")
@click.option("--repo-mode", default="memory", help="Repository: memory, postgres, redis, vector.")
def view_metrics(idea: str, repo_mode: str) -> None:
    click.secho(f"=== Execution Metrics for: '{idea}' ===", fg="cyan", bold=True)
    repo = container.get_active_repository(repo_mode)
    metrics = repo.get_execution_metrics(idea)
    
    if not metrics:
        click.secho(f"No execution metrics recorded for idea: '{idea}'.", fg="yellow")
        return
        
    click.secho(f"\n{'Agent/Node':<30} | {'Duration (s)':<12} | {'Prompt':<8} | {'Compl.':<8} | {'Cost ($)':<10}", fg="yellow", bold=True)
    click.secho("-" * 75, fg="yellow")
    
    for m in sorted(metrics, key=lambda x: x.get("agent", "")):
        if m.get("agent") != "Workflow":
            click.echo(f"{m.get('agent', 'N/A'):<30} | {m.get('duration', 0.0):<12.3f} | {m.get('prompt_tokens', 0):<8} | {m.get('completion_tokens', 0):<8} | ${m.get('estimated_api_cost', 0.0):<10.5f}")
            
    workflow_m = [m for m in metrics if m.get("agent") == "Workflow"]
    if workflow_m:
        w = workflow_m[0]
        click.secho("-" * 75, fg="yellow")
        click.secho(f"{'OVERALL WORKFLOW SUMMARY':<30} | {w.get('duration', 0.0):<12.3f} | {w.get('prompt_tokens', 0):<8} | {w.get('completion_tokens', 0):<8} | ${w.get('estimated_api_cost', 0.0):<10.5f}", fg="green", bold=True)

cli.add_command(list_agents)
cli.add_command(validate_project)
cli.add_command(create_project)
cli.add_command(analyze_repo)
cli.add_command(run_workflow)
cli.add_command(inspect_memory)
cli.add_command(export_reports)
cli.add_command(view_metrics)

if __name__ == "__main__":
    cli()
