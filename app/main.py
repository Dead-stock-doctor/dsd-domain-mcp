"""domain_mcp (B, :8101): read-only MCP tools the orchestrator uses, served at /mcp."""
import logging

from fastmcp import FastMCP
from starlette.requests import Request
from starlette.responses import JSONResponse

from dsd_common.metrics import instrument

from .settings import settings
from .tools import TOOLS

SERVICE = "domain_mcp"
READ_ONLY = {"readOnlyHint": True, "idempotentHint": True, "openWorldHint": False}

logging.basicConfig(level=settings.log_level, format="%(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)

mcp = FastMCP(SERVICE)
for tool in TOOLS.values():
    mcp.tool(tool, annotations=READ_ONLY)


@mcp.custom_route("/health", methods=["GET"])
async def health(_: Request) -> JSONResponse:
    return JSONResponse({"service": SERVICE, "status": "ok"})


app = mcp.http_app()
instrument(app)
