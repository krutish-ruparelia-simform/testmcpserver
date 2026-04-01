from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class ProjectMatch(BaseModel):
    id: str
    name: str
    status: str | None = None
    owner: str | None = None
    raw: dict[str, Any] = Field(default_factory=dict)


class TaskSummary(BaseModel):
    id: str
    name: str
    status: str | None = None
    priority: str | None = None
    owner: str | None = None
    due_date: str | None = None
    is_closed: bool = False
    raw: dict[str, Any] = Field(default_factory=dict)


class ProjectSnapshot(BaseModel):
    project: ProjectMatch
    open_tasks: list[TaskSummary] = Field(default_factory=list)
    closed_tasks: list[TaskSummary] = Field(default_factory=list)
    overdue_tasks: list[TaskSummary] = Field(default_factory=list)
    raw_project: dict[str, Any] = Field(default_factory=dict)
    collected_at: datetime = Field(default_factory=datetime.utcnow)


class RegisteredDocument(BaseModel):
    name: str
    source: Literal["inline", "path"] = "inline"
    content: str
    stored_path: str | None = None
    tags: list[str] = Field(default_factory=list)
    added_at: datetime = Field(default_factory=datetime.utcnow)


class DocumentInsight(BaseModel):
    name: str
    bullets: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    blockers: list[str] = Field(default_factory=list)
    next_steps: list[str] = Field(default_factory=list)


class WeeklyReportSection(BaseModel):
    title: str
    content: str


class WeeklyReportPackage(BaseModel):
    project_name: str
    client_name: str | None = None
    reporting_period: str
    overall_status: str
    sections: list[WeeklyReportSection] = Field(default_factory=list)
    supporting_documents: list[str] = Field(default_factory=list)
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    markdown: str
    json_payload: dict[str, Any]
    saved_markdown_path: str | None = None
    saved_json_path: str | None = None
