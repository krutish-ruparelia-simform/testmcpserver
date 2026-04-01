# Zoho Weekly Report MCP

A custom MCP server and Claude-ready plugin scaffold for generating weekly project reports from:

1. **Zoho Projects** data selected by the user via project name
2. **User-provided documents** such as call notes, PRDs, SOWs, meeting summaries, and status inputs
3. A **weekly report template layer** that can be adapted to your exact master Excel format

This package is designed for two usage modes:

- **Remote MCP / Claude custom connector** for hosted usage
- **Local MCP / Claude Code** for development or project-scoped workflows

## What this server does

- finds a Zoho project by name
- pulls project details and recent tasks
- accepts user-uploaded document text or local file paths
- extracts simple highlights from those documents
- builds a structured weekly report package
- saves the report as Markdown and JSON for downstream formatting

## Important note about the weekly report master format

The Excel workbook visible in the available files looked like a **Zoho sprint planning workbook**, not a weekly status master workbook. Because of that, this scaffold includes a configurable template file at:

- `src/zoho_weekly_report_mcp/templates/weekly_report_template.yaml`

When you have the **actual weekly report master Excel**, map its sections/columns into that template file or extend `report_builder.py` to export directly into the workbook.

## Project structure

```text
zoho-weekly-report-mcp/
├── README.md
├── Dockerfile
├── .env.example
├── pyproject.toml
├── claude_prompt_for_plugin.md
├── claude_code_mcp.json
├── src/
│   └── zoho_weekly_report_mcp/
│       ├── __init__.py
│       ├── config.py
│       ├── models.py
│       ├── zoho_client.py
│       ├── document_store.py
│       ├── report_builder.py
│       ├── server.py
│       └── templates/
│           └── weekly_report_template.yaml
└── reports/
```

## Environment variables

Copy `.env.example` to `.env` and fill in your values.

Required:

- `ZOHO_API_BASE`
- `ZOHO_PORTAL_ID`
- `ZOHO_AUTH_TOKEN`

Optional:

- `MCP_HOST`
- `MCP_PORT`
- `UPLOAD_DIR`
- `REPORT_DIR`
- `ZOHO_PROJECTS_PATH`
- `ZOHO_TASKS_PATH`

## Local setup

```bash
uv venv
source .venv/bin/activate
uv pip install -e .
cp .env.example .env
python -m zoho_weekly_report_mcp.server
```

By default the streamable HTTP endpoint is expected at:

```text
http://localhost:8000/mcp
```

## Claude custom connector setup

### Claude web / desktop using remote MCP

1. Host this server on a public HTTPS URL.
2. In Claude, open **Settings > Connectors**.
3. Add a **custom connector** using your remote MCP URL.
4. Enable the connector for the conversation.

### Claude Code using project MCP config

Use the included `claude_code_mcp.json` as a starting point.

## Recommended deployment options

- Render
- Railway
- Fly.io
- Azure App Service
- ECS / Fargate

## Azure App Service Deployment

### Option 1: Deploy using Azure CLI

```bash
# Login to Azure
az login

# Create a resource group
az group create --name myResourceGroup --location eastus

# Create an App Service plan
az appservice plan create --name myAppServicePlan --resource-group myResourceGroup --sku B1 --is-linux

# Create the web app
az webapp create --resource-group myResourceGroup --plan myAppServicePlan --name my-unique-app-name --runtime "PYTHON|3.11"

# Configure startup command
az webapp config set --resource-group myResourceGroup --name my-unique-app-name --startup-file "python -m zoho_weekly_report_mcp.server"

# Deploy from GitHub (configure GitHub first in Azure Portal)
az webapp deployment source config --resource-group myResourceGroup --name my-unique-app-name --repo-url https://github.com/krutishsimform/testmcpserver --branch main --manual-integration
```

### Option 2: Deploy using Docker Container

```bash
# Create a Web App for Containers
az webapp create --resource-group myResourceGroup --plan myAppServicePlan --name my-unique-app-name --deployment-container-image-name mcr.microsoft.com/azure-cli/appservice:latest

# Configure container settings
az webapp config container set --resource-group myResourceGroup --name my-unique-app-name --container-generic-config '{"image":"YOUR_DOCKERHUB_IMAGE:TAG","startupFile":""}'
```

### Environment Variables

Set these in Azure Portal > Configuration > Application settings:

- `ZOHO_API_BASE`
- `ZOHO_PORTAL_ID`
- `ZOHO_AUTH_TOKEN`
- `MCP_HOST` (default: 0.0.0.0)
- `MCP_PORT` (default: 8000)

## Suggested next extension

The final production version should usually add:

- Zoho V3 endpoint normalization for your exact tenant
- comment / worklog / milestone ingestion
- direct Excel export into your weekly master workbook
- authentication hardening and OAuth flow for team usage
- richer document parsing for PDF/DOCX/XLSX
