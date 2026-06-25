from typing import List, Dict, Optional
from pydantic import BaseModel, Field

class TechStack(BaseModel):
    frontend: str = Field(description="Recommended frontend framework, libraries, and design tools.")
    backend: str = Field(description="Recommended backend language, framework, and servers.")
    database: str = Field(description="Recommended database technology (SQL, NoSQL, Vector).")
    cache: str = Field(description="Recommended caching and session storage solution.")
    infrastructure: str = Field(description="Recommended deployment infrastructure (Docker, Kubernetes, Cloud).")
    dev_tools: List[str] = Field(default_factory=list, description="Recommended development tools, CI/CD interfaces, and linting tools.")


class ArchitectureProposal(BaseModel):
    patterns: List[str] = Field(default_factory=list, description="Design patterns to be used (e.g., Clean Architecture, Microservices).")
    components: Dict[str, str] = Field(default_factory=dict, description="Key system components and their responsibilities.")
    flow_description: str = Field(description="Detailed explanation of how user requests flow through the components.")


class DBTableField(BaseModel):
    name: str = Field(description="Column name.")
    type: str = Field(description="Data type.")
    constraints: Optional[str] = Field(None, description="Constraints like PRIMARY KEY, FOREIGN KEY, etc.")


class DBTable(BaseModel):
    name: str = Field(description="Table name.")
    columns: List[DBTableField] = Field(default_factory=list, description="List of columns.")


class DBRelationship(BaseModel):
    from_table: str = Field(description="Originating table.")
    to_table: str = Field(description="Target table.")
    cardinality: str = Field(description="Relationship type (one-to-many, many-to-many, etc.).")
    foreign_key: str = Field(description="Column acting as foreign key.")


class DatabaseProposal(BaseModel):
    tables: List[DBTable] = Field(default_factory=list, description="Defined database tables and fields.")
    relationships: List[DBRelationship] = Field(default_factory=list, description="Relationships connecting tables.")
    schema_diagram: str = Field(description="Mermaid or textual database ER diagram representing the schema.")


class APIEndpoint(BaseModel):
    path: str = Field(description="API endpoint route (e.g., /api/v1/events).")
    method: str = Field(description="HTTP request method (GET, POST, etc.).")
    description: str = Field(description="Functional description of the endpoint.")
    request_payload: Optional[str] = Field(None, description="Structure or description of the request body.")
    response_payload: str = Field(description="Structure or description of the response body.")


class APIProposal(BaseModel):
    endpoints: List[APIEndpoint] = Field(default_factory=list, description="List of core REST API endpoints.")
    error_handling: str = Field(description="Global API error handling strategy and standards.")


class FolderStructure(BaseModel):
    tree: str = Field(description="Visual text representation of the folder hierarchy (directory layout tree).")
    explanation: str = Field(description="Description of what each major directory contains.")


class Milestone(BaseModel):
    id: str = Field(description="Milestone ID (e.g. M-1).")
    title: str = Field(description="Title of milestone.")
    description: str = Field(description="Objective of the milestone.")
    target_sprint: str = Field(description="Expected sprint for completion.")


class DevelopmentRoadmap(BaseModel):
    milestones: List[Milestone] = Field(default_factory=list, description="Key milestones and checkpoints.")
    phases: List[str] = Field(default_factory=list, description="Iterative phases of development (e.g., Phase 1 MVP, Phase 2 Beta).")
    timeline: str = Field(description="Timeline description.")
    
    # Phase 3 Task Planner Extensions
    dependency_graph: Dict[str, List[str]] = Field(default_factory=dict, description="Directed relations mapping milestone/task dependencies.")
    critical_path: List[str] = Field(default_factory=list, description="Chronological sequence of critical tasks/milestones.")
    parallel_tasks: List[List[str]] = Field(default_factory=list, description="Groups of tasks that can run in parallel.")
    task_priorities: Dict[str, str] = Field(default_factory=dict, description="Priority matrix mapping task/milestone IDs.")
    estimated_complexity: Dict[str, str] = Field(default_factory=dict, description="Estimated story points or complexity per task/milestone.")
    engineering_timeline: str = Field(default="", description="Detailed engineering timeline details.")


class RiskItem(BaseModel):
    risk: str = Field(description="Description of the risk.")
    likelihood: str = Field(description="Likelihood (High, Medium, Low).")
    impact: str = Field(description="Impact level (High, Medium, Low).")
    mitigation: str = Field(description="Mitigation strategy.")


class RisksAndAssumptions(BaseModel):
    risks: List[RiskItem] = Field(default_factory=list, description="List of technical or product risks.")
    assumptions: List[str] = Field(default_factory=list, description="Key assumptions made for product and architecture.")
