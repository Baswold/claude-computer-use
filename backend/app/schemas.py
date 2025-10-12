from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field

from .models import ProjectStatus, RunStatus, StepType, WorkflowTrigger


class WorkflowStepBase(BaseModel):
    name: str
    description: Optional[str] = None
    order: int = Field(ge=0)
    action_type: StepType
    config: dict = Field(default_factory=dict)


class WorkflowStepCreate(WorkflowStepBase):
    pass


class WorkflowStepUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    order: Optional[int] = Field(default=None, ge=0)
    action_type: Optional[StepType] = None
    config: Optional[dict] = None


class WorkflowStepRead(WorkflowStepBase):
    id: int

    class Config:
        from_attributes = True


class WorkflowBase(BaseModel):
    name: str
    description: Optional[str] = None
    trigger: WorkflowTrigger = WorkflowTrigger.MANUAL


class WorkflowCreate(WorkflowBase):
    steps: List[WorkflowStepCreate] = Field(default_factory=list)


class WorkflowUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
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
    name: str
    description: Optional[str] = None
    owner: str
    status: ProjectStatus = ProjectStatus.ACTIVE


class ProjectCreate(ProjectBase):
    workflows: List[WorkflowCreate] = Field(default_factory=list)


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    owner: Optional[str] = None
    status: Optional[ProjectStatus] = None


class ProjectRead(ProjectBase):
    id: int
    created_at: datetime
    updated_at: datetime
    workflows: List[WorkflowRead] = Field(default_factory=list)

    class Config:
        from_attributes = True


class RunEventCreate(BaseModel):
    step_id: Optional[int] = None
    status: str
    message: str
    context: dict = Field(default_factory=dict)


class RunEventRead(BaseModel):
    id: int
    run_id: int
    step_id: Optional[int]
    status: str
    message: str
    context: dict
    timestamp: datetime

    class Config:
        from_attributes = True


class AutomationRunBase(BaseModel):
    triggered_by: str
    notes: Optional[str] = None


class AutomationRunCreate(AutomationRunBase):
    pass


class AutomationRunUpdate(BaseModel):
    status: Optional[RunStatus] = None
    notes: Optional[str] = None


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
