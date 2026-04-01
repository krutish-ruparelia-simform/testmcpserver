from __future__ import annotations

from pathlib import Path

from mcp.server.fastmcp import FastMCP

from .config import settings
from .document_store import DocumentStore
from .report_builder import WeeklyReportBuilder
from .zoho_client import ZohoProjectsClient


mcp = FastMCP("Zoho Weekly Report MCP", json_response=True)
zoho_client = ZohoProjectsClient(settings)
document_store = DocumentStore(settings.upload_dir)
report_builder = WeeklyReportBuilder(
    template_path=Path(__file__).parent / "templates" / "weekly_report_template.yaml",
    report_dir=settings.report_dir,
)


@mcp.tool()
def healthcheck() -> dict[str, str | bool]:
    """Return a simple health check and whether Zoho credentials are configured."""
    return {
        "server": "Zoho Weekly Report MCP",
        "status": "ok",
        "zoho_configured": settings.has_zoho_credentials,
    }


@mcp.tool()
async def find_project(project_name: str) -> list[dict]:
    """Find Zoho projects by name and return up to 10 candidate matches."""
    matches = await zoho_client.find_project_by_name(project_name)
    return [match.model_dump() for match in matches]


@mcp.tool()
async def sync_project_snapshot(project_name: str) -> dict:
    """Pull a project snapshot from Zoho using the user-supplied project name."""
    snapshot = await zoho_client.build_snapshot(project_name)
    return snapshot.model_dump(mode="json")


@mcp.tool()
def register_uploaded_document(name: str, content: str, tags: list[str] | None = None) -> dict:
    """Register document text copied or extracted from a user-uploaded file."""
    doc = document_store.register_inline(name=name, content=content, tags=tags)
    return doc.model_dump(mode="json")


@mcp.tool()
def register_document_from_path(path: str, tags: list[str] | None = None) -> dict:
    """Register a local text-like file by file path for local Claude Code workflows."""
    doc = document_store.register_path(path=path, tags=tags)
    return doc.model_dump(mode="json")


@mcp.tool()
def list_registered_documents() -> list[dict]:
    """List all currently registered supporting documents."""
    return [doc.model_dump(mode="json") for doc in document_store.list_documents()]


@mcp.tool()
def extract_document_highlights(document_names: list[str] | None = None) -> list[dict]:
    """Extract simple bullets, risks, blockers, and next steps from stored documents."""
    docs = document_store.get_documents(document_names)
    return [document_store.extract_insight(doc).model_dump(mode="json") for doc in docs]


@mcp.tool()
async def generate_weekly_report(
    project_name: str,
    client_name: str | None = None,
    reporting_period: str | None = None,
    document_names: list[str] | None = None,
    template_hint: str | None = None,
) -> dict:
    """Generate a weekly report from Zoho data plus registered supporting documents."""
    snapshot = await zoho_client.build_snapshot(project_name)
    docs = document_store.get_documents(document_names)
    insights = [document_store.extract_insight(doc) for doc in docs]
    report = report_builder.build(
        snapshot=snapshot,
        insights=insights,
        client_name=client_name,
        reporting_period=reporting_period,
        template_hint=template_hint,
    )
    return report.model_dump(mode="json")


def main() -> None:
    mcp.run(transport="streamable-http")


if __name__ == "__main__":
    main()
