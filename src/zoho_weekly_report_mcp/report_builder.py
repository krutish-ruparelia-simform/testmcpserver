from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import yaml

from .models import DocumentInsight, ProjectSnapshot, WeeklyReportPackage, WeeklyReportSection


class WeeklyReportBuilder:
    def __init__(self, template_path: Path, report_dir: Path) -> None:
        self.template_path = template_path
        self.report_dir = report_dir
        self.report_dir.mkdir(parents=True, exist_ok=True)

    def load_template(self) -> dict[str, Any]:
        return yaml.safe_load(self.template_path.read_text(encoding="utf-8"))

    def _overall_status(self, snapshot: ProjectSnapshot, insights: list[DocumentInsight]) -> str:
        if snapshot.overdue_tasks:
            return "Amber"
        if any(item.blockers for item in insights):
            return "Amber"
        return "Green"

    def _bullets_from_tasks(self, snapshot: ProjectSnapshot) -> list[str]:
        bullets: list[str] = []
        for task in snapshot.closed_tasks[:5]:
            bullets.append(f"Completed: {task.name}")
        for task in snapshot.open_tasks[:5]:
            bullets.append(f"In progress: {task.name}")
        return bullets[:8]

    def build(
        self,
        snapshot: ProjectSnapshot,
        insights: list[DocumentInsight],
        client_name: str | None = None,
        reporting_period: str | None = None,
        template_hint: str | None = None,
    ) -> WeeklyReportPackage:
        template = self.load_template()
        project_name = snapshot.project.name
        period = reporting_period or self._default_reporting_period()
        overall_status = self._overall_status(snapshot, insights)

        achievements = self._bullets_from_tasks(snapshot)
        risks = [item for insight in insights for item in (insight.risks + insight.blockers)]
        next_steps = [item for insight in insights for item in insight.next_steps]
        supporting_notes = [bullet for insight in insights for bullet in insight.bullets][:12]

        overdue_lines = [f"{task.name} (due: {task.due_date or 'N/A'})" for task in snapshot.overdue_tasks[:10]]
        open_lines = [f"{task.name} — {task.status or 'No status'}" for task in snapshot.open_tasks[:10]]

        sections = [
            WeeklyReportSection(
                title=template["sections"][0]["title"],
                content=(
                    f"Project: {project_name}\n"
                    f"Client: {client_name or 'Not provided'}\n"
                    f"Reporting Period: {period}\n"
                    f"Overall Status: {overall_status}\n"
                    f"Template Hint: {template_hint or 'Default YAML template'}"
                ),
            ),
            WeeklyReportSection(
                title=template["sections"][1]["title"],
                content=self._to_bullets(achievements or ["No notable completed or in-progress items found."]),
            ),
            WeeklyReportSection(
                title=template["sections"][2]["title"],
                content=self._to_bullets(open_lines or ["No open work items pulled from Zoho."]),
            ),
            WeeklyReportSection(
                title=template["sections"][3]["title"],
                content=self._to_bullets(risks or ["No explicit risks or blockers extracted."]),
            ),
            WeeklyReportSection(
                title=template["sections"][4]["title"],
                content=self._to_bullets(next_steps or ["Next steps were not explicitly captured in the inputs."]),
            ),
            WeeklyReportSection(
                title=template["sections"][5]["title"],
                content=self._to_bullets(overdue_lines or ["No overdue tasks detected from the retrieved Zoho tasks."]),
            ),
            WeeklyReportSection(
                title=template["sections"][6]["title"],
                content=self._to_bullets(supporting_notes or ["No supporting notes were extracted from uploaded documents."]),
            ),
        ]

        markdown = self._render_markdown(project_name, period, overall_status, sections)
        json_payload = {
            "project_name": project_name,
            "client_name": client_name,
            "reporting_period": period,
            "overall_status": overall_status,
            "sections": [section.model_dump() for section in sections],
            "supporting_documents": [insight.name for insight in insights],
        }

        md_path = self.report_dir / f"{self._slug(project_name)}-weekly-report.md"
        json_path = self.report_dir / f"{self._slug(project_name)}-weekly-report.json"
        md_path.write_text(markdown, encoding="utf-8")
        json_path.write_text(json.dumps(json_payload, indent=2), encoding="utf-8")

        return WeeklyReportPackage(
            project_name=project_name,
            client_name=client_name,
            reporting_period=period,
            overall_status=overall_status,
            sections=sections,
            supporting_documents=[insight.name for insight in insights],
            markdown=markdown,
            json_payload=json_payload,
            saved_markdown_path=str(md_path),
            saved_json_path=str(json_path),
        )

    @staticmethod
    def _default_reporting_period() -> str:
        today = datetime.utcnow().date()
        start = today - timedelta(days=6)
        return f"{start.isoformat()} to {today.isoformat()}"

    @staticmethod
    def _to_bullets(items: list[str]) -> str:
        return "\n".join(f"- {item}" for item in items)

    @staticmethod
    def _slug(value: str) -> str:
        return "-".join(value.lower().strip().split())

    @staticmethod
    def _render_markdown(
        project_name: str,
        reporting_period: str,
        overall_status: str,
        sections: list[WeeklyReportSection],
    ) -> str:
        lines = [
            f"# Weekly Report — {project_name}",
            "",
            f"**Reporting Period:** {reporting_period}",
            f"**Overall Status:** {overall_status}",
            "",
        ]
        for section in sections:
            lines.append(f"## {section.title}")
            lines.append(section.content)
            lines.append("")
        return "\n".join(lines)
