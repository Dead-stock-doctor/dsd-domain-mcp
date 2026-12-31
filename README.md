<!-- repo-header -->
# dsd-domain-mcp

Part of Dead Stock Doctor: the whole system, its docs and how to run it are in [dead-stock-doctor/dsd-platform](https://github.com/dead-stock-doctor/dsd-platform).

**In short:**

- MCP server with read-only tools for agents: at-risk batches, stock, day context, lessons and posteriors.
- Gives agents data, never the power to change a price.
- Reads the simulator's context, or dsd-context with `CONTEXT_SOURCE=live`.
- Served at `/mcp`.
- Owner: team-orchestration.

- **Owner:** Mohammad (B), team `@dead-stock-doctor/team-orchestration`
- **Port:** 8101
- **Image:** `ghcr.io/dead-stock-doctor/dsd-domain-mcp:<git sha>` (and `:main`)

## Run

```sh
docker build -t dsd-domain-mcp . && docker run --env-file .env -p 8101:8101 dsd-domain-mcp
# or the whole system: see dsd-platform (make clone-all && make up)
```

## Test

```sh
uv sync
uv run ruff check .
uv run pytest -q
```

<!-- /repo-header -->

# domain_mcp

Domain MCP server: read-only tools the orchestrator uses to build an `AgentTask`.

- **Owner:** B
- **Port:** 8101

MCP endpoint `/mcp`, health check `GET /health`. Tools: `get_at_risk_batches`, `get_stock`,
`get_day_context(sim_day)`, `get_lessons(situation, category, k)`, `get_posteriors(keys)`.

Every upstream answer is checked against `dsd_contracts`, so a contract mistake is reported with the URL
that made it. Retired and candidate lessons are dropped here, whatever memory returns.

`get_day_context` asks the simulator by default; with `CONTEXT_SOURCE=live` it asks the context service
(`CONTEXT_URL`) and falls back to the simulator when that has no record or is down (D62).

Settings: `INVENTORY_URL`, `SIMULATOR_URL`, `MEMORY_URL`, `CONTEXT_SOURCE`, `CONTEXT_URL`, `LOG_LEVEL`. Test: `uv run pytest`
