from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import List, Optional

from sqlalchemy import JSON, Enum as SQLEnum, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class ProjectStatus(str, Enum):  # type: ignore[misc]
    ACTIVE = "active"
    PAUSED = "paused"
    ARCHIVED = "archived"


class WorkflowTrigger(str, Enum):  # type: ignore[misc]
    MANUAL = "manual"
    SCHEDULED = "scheduled"
    EVENT = "event"


class RunStatus(str, Enum):  # type: ignore[misc]
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class StepType(str, Enum):  # type: ignore[misc]
    BROWSER = "browser"
    COMMAND = "command"
    API = "api"
    HUMAN = "human"


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text())
    owner: Mapped[str] = mapped_column(String(120), nullable=False)
    status: Mapped[ProjectStatus] = mapped_column(SQLEnum(ProjectStatus), default=ProjectStatus.ACTIVE)
    created_at: Mapped[datetime] = mapped_column(default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(default=func.now(), onupdate=func.now(), nullable=False)

    workflows: Mapped[List["Workflow"]] = relationship(
        "Workflow", back_populates="project", cascade="all, delete-orphan"
    )


class Workflow(Base):
    __tablename__ = "workflows"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text())
    trigger: Mapped[WorkflowTrigger] = mapped_column(
        SQLEnum(WorkflowTrigger), default=WorkflowTrigger.MANUAL, nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(default=func.now(), nullable=False)

    project: Mapped[Project] = relationship("Project", back_populates="workflows")
    steps: Mapped[List["WorkflowStep"]] = relationship(
        "WorkflowStep", order_by="WorkflowStep.order", back_populates="workflow", cascade="all, delete-orphan"
    )
    runs: Mapped[List["AutomationRun"]] = relationship(
        "AutomationRun", back_populates="workflow", cascade="all, delete-orphan"
    )


class WorkflowStep(Base):
    __tablename__ = "workflow_steps"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    workflow_id: Mapped[int] = mapped_column(ForeignKey("workflows.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text())
    order: Mapped[int] = mapped_column(Integer, nullable=False)
    action_type: Mapped[StepType] = mapped_column(SQLEnum(StepType), nullable=False)
    config: Mapped[dict] = mapped_column(JSON, default=dict)

    workflow: Mapped[Workflow] = relationship("Workflow", back_populates="steps")
    events: Mapped[List["RunEvent"]] = relationship("RunEvent", back_populates="step")


class AutomationRun(Base):
    __tablename__ = "automation_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    workflow_id: Mapped[int] = mapped_column(ForeignKey("workflows.id", ondelete="CASCADE"), nullable=False)
    status: Mapped[RunStatus] = mapped_column(SQLEnum(RunStatus), default=RunStatus.PENDING)
    triggered_by: Mapped[str] = mapped_column(String(120), nullable=False)
    started_at: Mapped[datetime] = mapped_column(default=func.now(), nullable=False)
    finished_at: Mapped[Optional[datetime]] = mapped_column(default=None)
    notes: Mapped[Optional[str]] = mapped_column(Text())

    workflow: Mapped[Workflow] = relationship("Workflow", back_populates="runs")
    events: Mapped[List["RunEvent"]] = relationship(
        "RunEvent", back_populates="run", cascade="all, delete-orphan", order_by="RunEvent.timestamp"
    )


class RunEvent(Base):
    __tablename__ = "run_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("automation_runs.id", ondelete="CASCADE"), nullable=False)
    step_id: Mapped[Optional[int]] = mapped_column(ForeignKey("workflow_steps.id", ondelete="SET NULL"))
    status: Mapped[str] = mapped_column(String(60), nullable=False)
    message: Mapped[str] = mapped_column(Text(), nullable=False)
    context: Mapped[dict] = mapped_column(JSON, default=dict)
    timestamp: Mapped[datetime] = mapped_column(default=func.now(), nullable=False)

    run: Mapped[AutomationRun] = relationship("AutomationRun", back_populates="events")
    step: Mapped[Optional[WorkflowStep]] = relationship("WorkflowStep", back_populates="events")
