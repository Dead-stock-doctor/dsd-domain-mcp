# domain_mcp

Domain MCP server: read-only tools the orchestrator uses.

- **Owner:** B
- **Port:** 8101

## Endpoints

- `GET /health`
MCP tools (not HTTP): `get_at_risk_batches`, `get_stock`, `get_day_context`, `get_lessons`, `get_posteriors` (stubs in `app/tools.py`).

Stub endpoints answer **501** `{"todo": "B"}`; request and response models come from `dsd_contracts.api` (see `docs/spec/03-http-apis.md`).

## Run

```bash
uv sync --all-packages            # from the repo root
cd services/domain_mcp
uv run pytest
uv run uvicorn app.main:app --reload --port 8101
```
