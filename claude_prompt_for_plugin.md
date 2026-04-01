# Claude Prompt — Zoho Weekly Report Plugin + Custom MCP Server

Build and refine a production-ready **custom MCP server** named **Zoho Weekly Report MCP**.

## Goal

Create a plugin that lets a user generate a weekly report by:

1. entering a **Zoho project/client name**,
2. fetching the relevant data from **Zoho Projects**,
3. combining it with **documents uploaded by the user**,
4. mapping all of that into the **weekly report master format** from the attached Excel workbook,
5. producing a final structured report output.

## Core behavior

The plugin must:

- ask for or accept a **project name / client name** from the user,
- locate the matching Zoho project,
- fetch recent project activity for the reporting window,
- incorporate supporting evidence from uploaded documents,
- generate a report aligned to the weekly report master template,
- return both:
  - a clean **Markdown report**, and
  - a **structured JSON payload** that can be used to fill Excel later.

## Minimum Zoho data to extract

Use the Zoho API integration to fetch at least:

- project metadata
- open tasks
- recently closed tasks
- delayed items
- blockers / dependencies if available
- milestone or sprint context if available
- owners / assignees if available
- recent updates within the selected reporting period

If exact endpoints differ by tenant, keep the client configurable through environment variables.

## Document handling requirements

The plugin must support uploaded documents such as:

- meeting notes
- MOMs
- PRD / SOW / BRD files
- audit reports
- client emails or copied summaries
- risk logs

For each uploaded document:

- capture source name
- extract key bullets
- surface risks, blockers, decisions, commitments, and next steps
- preserve traceability back to the source file name

## Output sections

Unless the attached Excel master specifies something different, structure the weekly report into sections such as:

- Client / Project Name
- Reporting Period
- Overall Status
- Key Accomplishments This Week
- Planned Work Next Week
- Risks / Blockers
- Decisions / Support Needed
- Timeline / Milestone Notes
- Supporting Notes from Uploaded Documents

## Engineering requirements

- Use **Python** and the official **MCP Python SDK**.
- Implement the server using **FastMCP**.
- Expose clear tools for:
  - finding projects,
  - syncing Zoho activity,
  - registering uploaded documents,
  - generating weekly reports,
  - exporting Markdown / JSON.
- Run over **streamable HTTP** so it can be hosted as a remote MCP server.
- Keep all secrets in environment variables.
- Avoid logging secrets.
- Add validation and graceful error handling.

## File layout expectations

Create or refine files similar to:

- `server.py`
- `zoho_client.py`
- `document_store.py`
- `report_builder.py`
- `models.py`
- `templates/weekly_report_template.yaml`
- `README.md`
- `.env.example`
- `Dockerfile`

## Important behavior rules

- The Zoho project name will be provided by the user.
- Uploaded documents should influence the final report, especially for risks, meeting notes, clarifications, and next actions.
- If the Excel master format contains specific columns or sheet names, adapt the report builder to that schema.
- When data is missing, clearly mark it as `Not available` instead of guessing.
- Keep the architecture extensible for future direct Excel export.

## Desired end result

A deployable MCP server that can be added to Claude as a custom connector and used to generate weekly project reports from Zoho plus user documents.
