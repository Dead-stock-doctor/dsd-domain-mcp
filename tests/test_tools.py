import httpx
import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError

from app import tools
from app.main import mcp
from dsd_contracts.api import MCP_TOOLS

LESSON = {"lesson_id": "l1", "situation": "s", "advice": "a", "alpha": 1, "beta": 1, "evidence": "",
          "category": None, "times_used": 0}


@pytest.fixture
def upstream(monkeypatch):
    requests = []
    replies = {}

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return replies[request.url.path]

    monkeypatch.setattr(tools, "http", httpx.AsyncClient(transport=httpx.MockTransport(handler)))
    return replies, requests


async def call(tool, args):
    async with Client(mcp) as client:
        return (await client.call_tool(tool, args)).structured_content


async def test_only_the_contract_tools_are_exposed():
    async with Client(mcp) as client:
        listed = await client.list_tools()
    assert {t.name for t in listed} == set(MCP_TOOLS)
    assert all(t.annotations.read_only_hint for t in listed)


async def test_retired_and_candidate_lessons_are_filtered(upstream):
    replies, requests = upstream
    replies["/lessons/search"] = httpx.Response(
        200, json=[LESSON | {"lesson_id": s, "status": s} for s in ("pinned", "retired", "candidate", "active")]
    )
    result = await call("get_lessons", {"situation": "milk", "category": "dairy"})
    assert requests[0].url.params["category"] == "dairy"
    assert [lesson["lesson_id"] for lesson in result["result"]] == ["pinned", "active"]


async def test_posterior_keys_are_sent_as_repeated_parameters(upstream):
    replies, requests = upstream
    replies["/posteriors"] = httpx.Response(200, json={"dairy:6-12:10": {"alpha": 3, "beta": 2}})
    result = await call("get_posteriors", {"keys": ["dairy:6-12:10", "dairy:6-12:20"]})
    assert requests[0].url.params.get_list("keys") == ["dairy:6-12:10", "dairy:6-12:20"]
    assert result.get("result", result) == {"dairy:6-12:10": {"alpha": 3.0, "beta": 2.0}}


@pytest.mark.parametrize(
    ("reply", "message"),
    [(httpx.Response(503), "answered 503"), (httpx.Response(200, json=[{}]), "broke the contract")],
)
async def test_upstream_problems_are_named(upstream, reply, message):
    replies, _ = upstream
    replies["/stock"] = reply
    with pytest.raises(ToolError, match=message):
        await call("get_stock", {})
