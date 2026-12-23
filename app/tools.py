"""MCP tools served by domain_mcp (owner: B). Read-only views the orchestrator uses to build an AgentTask."""
from collections.abc import Callable

from dsd_contracts.api import MCP_TOOLS


def _todo(name: str) -> Callable:
    async def tool(**kwargs):
        raise NotImplementedError(f"TODO (B): MCP tool {name}")
    tool.__name__ = name
    return tool


TOOLS: dict[str, Callable] = {name: _todo(name) for name in MCP_TOOLS}
