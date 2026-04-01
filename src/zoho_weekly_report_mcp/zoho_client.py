from __future__ import annotations

from datetime import datetime
from typing import Any

import httpx

from .config import Settings
from .models import ProjectMatch, ProjectSnapshot, TaskSummary


class ZohoProjectsClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": self.settings.zoho_auth_token,
            "Accept": "application/json",
        }

    def _url(self, path_template: str, **kwargs: str) -> str:
        path = path_template.format(portal_id=self.settings.zoho_portal_id, **kwargs)
        return f"{self.settings.zoho_api_base.rstrip('/')}{path}"

    async def _get_json(self, url: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url, headers=self._headers(), params=params)
            response.raise_for_status()
            return response.json()

    async def list_projects(self) -> list[ProjectMatch]:
        if not self.settings.has_zoho_credentials:
            raise RuntimeError("Zoho credentials are missing. Fill .env before calling Zoho tools.")

        url = self._url(self.settings.zoho_projects_path)
        payload = await self._get_json(url)

        candidates = []
        raw_projects = payload.get("projects") or payload.get("data") or payload.get("projects_list") or []
        for item in raw_projects:
            candidates.append(
                ProjectMatch(
                    id=str(item.get("id") or item.get("project_id") or item.get("ID") or ""),
                    name=str(item.get("name") or item.get("project_name") or ""),
                    status=item.get("status_name") or item.get("status"),
                    owner=(item.get("owner_name") or item.get("owner") or None),
                    raw=item,
                )
            )
        return [project for project in candidates if project.id and project.name]

    async def find_project_by_name(self, project_name: str) -> list[ProjectMatch]:
        normalized = project_name.strip().lower()
        results = await self.list_projects()
        exact = [p for p in results if p.name.lower() == normalized]
        if exact:
            return exact
        partial = [p for p in results if normalized in p.name.lower()]
        return partial[:10]

    async def get_project_detail(self, project_id: str) -> dict[str, Any]:
        url = self._url(self.settings.zoho_project_detail_path, project_id=project_id)
        payload = await self._get_json(url)
        return payload

    async def list_tasks(self, project_id: str) -> list[TaskSummary]:
        url = self._url(self.settings.zoho_tasks_path, project_id=project_id)
        payload = await self._get_json(url)
        raw_tasks = payload.get("tasks") or payload.get("data") or []
        tasks: list[TaskSummary] = []
        for item in raw_tasks:
            status = item.get("status") or item.get("status_name") or ""
            is_closed = str(status).lower() in {"closed", "completed", "done"}
            due_date = (
                item.get("due_date")
                or item.get("end_date")
                or item.get("due_date_long")
                or None
            )
            tasks.append(
                TaskSummary(
                    id=str(item.get("id") or item.get("task_id") or ""),
                    name=str(item.get("name") or item.get("task_name") or "Untitled task"),
                    status=status or None,
                    priority=item.get("priority") or None,
                    owner=item.get("owner_name") or item.get("person_responsible") or None,
                    due_date=str(due_date) if due_date else None,
                    is_closed=is_closed,
                    raw=item,
                )
            )
        return [task for task in tasks if task.id]

    async def build_snapshot(self, project_name: str) -> ProjectSnapshot:
        matches = await self.find_project_by_name(project_name)
        if not matches:
            raise ValueError(f"No Zoho project found for '{project_name}'.")

        project = matches[0]
        raw_project = await self.get_project_detail(project.id)
        tasks = await self.list_tasks(project.id)

        today = datetime.utcnow().date()
        open_tasks = [task for task in tasks if not task.is_closed]
        closed_tasks = [task for task in tasks if task.is_closed]
        overdue_tasks: list[TaskSummary] = []
        for task in open_tasks:
            if task.due_date:
                try:
                    parsed = datetime.fromisoformat(str(task.due_date)[:10]).date()
                    if parsed < today:
                        overdue_tasks.append(task)
                except ValueError:
                    continue

        return ProjectSnapshot(
            project=project,
            open_tasks=open_tasks,
            closed_tasks=closed_tasks,
            overdue_tasks=overdue_tasks,
            raw_project=raw_project,
        )
