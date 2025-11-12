from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, field_validator

from .models import ProjectStatus, RunStatus, StepType, WorkflowTrigger


class WorkflowStepBase(BaseModel):
    name: str = Field(min_length=1, max_length=200, description="Step name (1-200 characters)")
    description: Optional[str] = Field(None, max_length=1000, description="Step description (max 1000 characters)")
    order: int = Field(ge=0, description="Step execution order (non-negative)")
    action_type: StepType
    config: Dict[str, Any] = Field(default_factory=dict, description="Step configuration as JSON")


class WorkflowStepCreate(WorkflowStepBase):
    pass


class WorkflowStepUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    order: Optional[int] = Field(None, ge=0)
    action_type: Optional[StepType] = None
    config: Optional[Dict[str, Any]] = None


class WorkflowStepRead(WorkflowStepBase):
    id: int

    class Config:
        from_attributes = True


class WorkflowBase(BaseModel):
    name: str = Field(min_length=1, max_length=200, description="Workflow name (1-200 characters)")
    description: Optional[str] = Field(None, max_length=1000, description="Workflow description (max 1000 characters)")
    trigger: WorkflowTrigger = WorkflowTrigger.MANUAL


class WorkflowCreate(WorkflowBase):
    steps: List[WorkflowStepCreate] = Field(default_factory=list, description="List of workflow steps")


class WorkflowUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    trigger: Optional[WorkflowTrigger] = None
    steps: Optional[List[WorkflowStepCreate]] = None


class WorkflowRead(WorkflowBase):
    id: int
    project_id: int
    created_at: datetime
    steps: List[WorkflowStepRead] = Field(default_factory=list)

    class Config:
        from_attributes = True


class ProjectBase(BaseModel):
    name: str = Field(min_length=1, max_length=200, description="Project name (1-200 characters)")
    description: Optional[str] = Field(None, max_length=2000, description="Project description (max 2000 characters)")
    owner: str = Field(min_length=1, max_length=100, description="Project owner name or email (1-100 characters)")
    status: ProjectStatus = ProjectStatus.ACTIVE


class ProjectCreate(ProjectBase):
    workflows: List[WorkflowCreate] = Field(default_factory=list, description="Initial workflows for the project")


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    owner: Optional[str] = Field(None, min_length=1, max_length=100)
    status: Optional[ProjectStatus] = None


class ProjectRead(ProjectBase):
    id: int
    created_at: datetime
    updated_at: datetime
    workflows: List[WorkflowRead] = Field(default_factory=list)

    class Config:
        from_attributes = True


class RunEventCreate(BaseModel):
    step_id: Optional[int] = Field(None, description="Associated workflow step ID")
    status: str = Field(min_length=1, max_length=50, description="Event status (1-50 characters)")
    message: str = Field(min_length=1, max_length=1000, description="Event message (1-1000 characters)")
    context: Dict[str, Any] = Field(default_factory=dict, description="Event context as JSON")


class RunEventRead(BaseModel):
    id: int
    run_id: int
    step_id: Optional[int]
    status: str
    message: str
    context: Dict[str, Any]
    timestamp: datetime

    class Config:
        from_attributes = True


class AutomationRunBase(BaseModel):
    triggered_by: str = Field(min_length=1, max_length=100, description="Who or what triggered the run (1-100 characters)")
    notes: Optional[str] = Field(None, max_length=2000, description="Run notes (max 2000 characters)")


class AutomationRunCreate(AutomationRunBase):
    pass


class AutomationRunUpdate(BaseModel):
    status: Optional[RunStatus] = None
    notes: Optional[str] = Field(None, max_length=2000)


class AutomationRunRead(AutomationRunBase):
    id: int
    workflow_id: int
    status: RunStatus
    started_at: datetime
    finished_at: Optional[datetime]
    events: List[RunEventRead] = Field(default_factory=list)

    class Config:
        from_attributes = True


class DashboardMetrics(BaseModel):
    total_projects: int
    active_workflows: int
    runs_last_7_days: int
    success_rate: float
    average_run_time_minutes: float
