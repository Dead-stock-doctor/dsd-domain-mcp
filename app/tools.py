"""MCP tools served by domain_mcp (owner: B). Read-only views the orchestrator uses to build an AgentTask."""
import json
import logging
from collections.abc import Callable
from typing import Annotated, Any

import httpx
from fastmcp.exceptions import ToolError
from fastmcp.server.dependencies import get_http_headers
from pydantic import Field, TypeAdapter, ValidationError

from dsd_contracts import Beta, DayContext, StockItem
from dsd_contracts.api import BatchRecord, LessonView

from .settings import settings

log = logging.getLogger("domain_mcp")
http = httpx.AsyncClient(timeout=10)


async def _get(url: str, model: Any, **params: Any) -> Any:
    """GET a teammate's API and check the answer against the shared contract."""
    run_id = get_http_headers().get("x-run-id")
    status: int | str = "error"
    try:
        response = await http.get(url, params=params, headers={"X-Run-Id": run_id} if run_id else None)
        status = response.status_code
        response.raise_for_status()
        return TypeAdapter(model).validate_json(response.content)
    except httpx.HTTPStatusError as exc:
        raise ToolError(f"{url} answered {exc.response.status_code}") from exc
    except httpx.HTTPError as exc:
        raise ToolError(f"{url} is unreachable: {type(exc).__name__}") from exc
    except ValidationError as exc:
        raise ToolError(f"{url} broke the contract: {exc}") from exc
    finally:
        log.info(json.dumps({"run_id": run_id, "msg": "upstream", "url": url, "status": status}))


async def get_at_risk_batches() -> list[BatchRecord]:
    """Batches likely to expire unsold, with their price floor."""
    return await _get(f"{settings.inventory_url}/batches", list[BatchRecord], at_risk="true")


async def get_stock() -> list[StockItem]:
    """Units and price of every SKU in the store."""
    return await _get(f"{settings.inventory_url}/stock", list[StockItem])


async def get_day_context(sim_day: Annotated[int, Field(ge=1)]) -> DayContext:
    """Weather, event and payday flag of a simulated day."""
    if settings.context_source == "live":
        try:
            return await _get(f"{settings.context_url}/context/{sim_day}", DayContext)
        except ToolError as exc:  # no real record for that day, or the service is down: a run must still go on
            log.warning(json.dumps({"msg": "context fallback to simulator", "sim_day": sim_day, "error": str(exc)}))
    return await _get(f"{settings.simulator_url}/day/{sim_day}/context", DayContext)


async def get_lessons(
    situation: str, category: str, k: Annotated[int, Field(ge=1, le=20)] = 5
) -> list[LessonView]:
    """The active or pinned lessons of a category closest to a situation, pinned first."""
    # Memory lists pinned lessons first whatever they are about, so the category must be a filter.
    lessons = await _get(f"{settings.memory_url}/lessons/search", list[LessonView],
                         situation=situation, category=category, k=k)
    # A retired lesson must never reach an agent, whatever memory returns.
    return [lesson for lesson in lessons if lesson.status in ("active", "pinned")][:k]


async def get_posteriors(keys: list[str]) -> dict[str, Beta]:
    """Beta posteriors for bandit arms, keyed category:bucket:arm. Unknown keys are omitted."""
    return await _get(f"{settings.memory_url}/posteriors", dict[str, Beta], keys=keys)


TOOLS: dict[str, Callable] = {
    tool.__name__: tool
    for tool in (get_at_risk_batches, get_stock, get_day_context, get_lessons, get_posteriors)
}
