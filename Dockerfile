FROM python:3.11-slim

WORKDIR /app

COPY pyproject.toml README.md ./
COPY src ./src
COPY claude_prompt_for_plugin.md ./
COPY claude_code_mcp.json ./

RUN pip install --no-cache-dir -e .

EXPOSE 8000

CMD ["python", "-m", "zoho_weekly_report_mcp.server"]
