from typing import List, Optional
from pydantic import BaseModel, Field

class ProductVision(BaseModel):
    title: str = Field(description="The formal title of the proposed software system.")
    vision_statement: str = Field(description="High-level vision statement of the product.")
    target_audience: List[str] = Field(default_factory=list, description="Primary user segments and target audience.")
    value_proposition: str = Field(description="The unique value proposition: why this software matters.")
    success_metrics: List[str] = Field(default_factory=list, description="Key success metrics for the product's launch.")


class UserPersona(BaseModel):
    name: str = Field(description="Name or demographic identifier of the persona.")
    role: str = Field(description="The user's role relative to the system (e.g. Student, Admin).")
    background: str = Field(description="Brief background of this user persona.")
    goals: List[str] = Field(default_factory=list, description="Goals the persona wants to achieve using the system.")
    pain_points: List[str] = Field(default_factory=list, description="Pain points or challenges they currently face.")


class UserStory(BaseModel):
    id: str = Field(description="Unique story ID (e.g., US-001).")
    title: str = Field(description="Short descriptive title of the user story.")
    narrative: str = Field(description="Narrative in standard format: 'As a... I want to... So that...'")
    acceptance_criteria: List[str] = Field(default_factory=list, description="List of acceptance criteria for validation.")
    epic_id: Optional[str] = Field(None, description="Associated Epic ID if applicable.")


class Epic(BaseModel):
    id: str = Field(description="Unique Epic ID (e.g., EP-01).")
    title: str = Field(description="High-level feature theme or epic title.")
    description: str = Field(description="Summary of the epic's purpose and scope.")
    user_stories: List[str] = Field(default_factory=list, description="List of associated User Story IDs.")


class Requirement(BaseModel):
    id: str = Field(description="Unique requirement ID (e.g., FR-001, NFR-001).")
    title: str = Field(description="Title of the requirement.")
    description: str = Field(description="Detailed description.")
    priority: str = Field(description="Priority classification, e.g., High, Medium, Low.")


class Requirements(BaseModel):
    functional: List[Requirement] = Field(default_factory=list, description="Functional capabilities of the system.")
    non_functional: List[Requirement] = Field(default_factory=list, description="Constraints, performance, security, reliability criteria.")


class Sprint(BaseModel):
    id: str = Field(description="Sprint identifier (e.g., Sprint-1).")
    name: str = Field(description="Name of the sprint.")
    goals: str = Field(description="Sprint goal/objectives.")
    stories: List[str] = Field(default_factory=list, description="List of User Story IDs assigned to this sprint.")


class SprintBacklog(BaseModel):
    sprints: List[Sprint] = Field(default_factory=list, description="Ordered sprints list comprising the sprint backlog.")
