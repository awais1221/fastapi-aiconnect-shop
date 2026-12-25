"""Calls the app over HTTP the way the browser does."""

import pytest
from fastapi.testclient import TestClient

from app import catalog
from app.main import app

HEADERS = {"accept": "application/json, text/event-stream", "mcp-protocol-version": "2025-11-25"}


@pytest.fixture(scope="module")
def client():
    with TestClient(app, base_url="http://localhost:8000") as test_client:
        yield test_client


def rpc(client, method, params=None, **headers):
    body = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}}
    return client.post("/api/mcp", json=body, headers={**HEADERS, **headers})


def call(client, name, arguments):
    return rpc(client, "tools/call", {"name": name, "arguments": arguments}).json()["result"]


def test_page_has_the_chat(client):
    page = client.get("/")
    assert page.status_code == 200
    assert '<aiconnect-chat variant="inline" mcp="/api/mcp"' in page.text
    assert "{{SITE_KEY}}" not in page.text


def test_json_api_lists_products(client):
    assert client.get("/api/products").json() == catalog.PRODUCTS


def test_tools_are_listed_as_read_only(client):
    tools = rpc(client, "tools/list").json()["result"]["tools"]
    assert {tool["name"] for tool in tools} == {"search_products", "get_product"}
    assert all(tool["annotations"]["readOnlyHint"] for tool in tools)


def test_search_tool_filters_by_price_and_stock(client):
    result = call(client, "search_products", {"query": "tents", "max_price_usd": 200, "in_stock_only": True})
    assert [product["id"] for product in result["structuredContent"]["products"]] == ["trail-tent"]


def test_best_match_comes_first():
    assert catalog.search_products("warm winter sleeping bag")[0]["id"] == "winter-bag"


def test_get_product(client):
    assert call(client, "get_product", {"product_id": "gas-stove"})["structuredContent"]["found"] is True
    assert call(client, "get_product", {"product_id": "nope"})["structuredContent"] == {"found": False, "product": None}


def test_invalid_argument_is_an_error(client):
    assert call(client, "search_products", {"max_price_usd": -1})["isError"] is True


def test_own_page_may_call_the_tools(client):
    assert rpc(client, "tools/list", origin="http://localhost:8000").status_code == 200


def test_other_sites_and_hosts_are_refused(client):
    assert rpc(client, "tools/list", origin="https://evil.example").status_code == 403
    assert rpc(client, "tools/list", host="evil.example").status_code == 421
