from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


@dataclass(slots=True)
class Settings:
    zoho_api_base: str = os.getenv("ZOHO_API_BASE", "https://projectsapi.zoho.com")
    zoho_portal_id: str = os.getenv("ZOHO_PORTAL_ID", "")
    zoho_auth_token: str = os.getenv("ZOHO_AUTH_TOKEN", "")

    zoho_projects_path: str = os.getenv(
        "ZOHO_PROJECTS_PATH",
        "/restapi/portal/{portal_id}/projects/",
    )
    zoho_project_detail_path: str = os.getenv(
        "ZOHO_PROJECT_DETAIL_PATH",
        "/restapi/portal/{portal_id}/projects/{project_id}/",
    )
    zoho_tasks_path: str = os.getenv(
        "ZOHO_TASKS_PATH",
        "/restapi/portal/{portal_id}/projects/{project_id}/tasks/",
    )

    mcp_host: str = os.getenv("MCP_HOST", "0.0.0.0")
    mcp_port: int = int(os.getenv("MCP_PORT", "8000"))
    upload_dir: Path = Path(os.getenv("UPLOAD_DIR", "./uploads"))
    report_dir: Path = Path(os.getenv("REPORT_DIR", "./reports"))
    default_lookback_days: int = int(os.getenv("DEFAULT_LOOKBACK_DAYS", "7"))

    def ensure_directories(self) -> None:
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.report_dir.mkdir(parents=True, exist_ok=True)

    @property
    def has_zoho_credentials(self) -> bool:
        return bool(self.zoho_portal_id and self.zoho_auth_token)


settings = Settings()
settings.ensure_directories()
