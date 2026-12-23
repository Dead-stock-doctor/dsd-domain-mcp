# domain_mcp

Domain MCP server: read-only tools the orchestrator uses to build an `AgentTask`.

- **Owner:** B
- **Port:** 8101

MCP endpoint `/mcp`, health check `GET /health`. Tools: `get_at_risk_batches`, `get_stock`,
`get_day_context(sim_day)`, `get_lessons(situation, category, k)`, `get_posteriors(keys)`.

Every upstream answer is checked against `dsd_contracts`, so a contract mistake is reported with the URL
that made it. Retired and candidate lessons are dropped here, whatever memory returns.

Settings: `INVENTORY_URL`, `SIMULATOR_URL`, `MEMORY_URL`, `LOG_LEVEL`. Test: `uv run pytest`
