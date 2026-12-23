"""domain_mcp (B, :8101): Domain MCP server: read-only tools the orchestrator uses. Stub: endpoints answer 501 until B builds them."""
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from .tools import TOOLS

SERVICE, OWNER = "domain_mcp", "B"
app = FastAPI(title="domain_mcp", description="Domain MCP server: read-only tools the orchestrator uses")


def todo() -> JSONResponse:
    return JSONResponse(status_code=501, content={"todo": OWNER})


@app.get("/health")
async def health() -> dict:
    return {"service": SERVICE, "status": "ok"}


# MCP tools, not HTTP: see app/tools.py. TODO (B): mount the MCP server.
assert TOOLS
