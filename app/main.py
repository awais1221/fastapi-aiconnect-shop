"""The FastAPI app: the shop page, a small JSON API, and the MCP server at /api/mcp."""

import os
from contextlib import asynccontextmanager
from html import escape
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from mcp.server.transport_security import TransportSecuritySettings

from . import catalog
from .tools import mcp

PAGE = Path(__file__).with_name("index.html")

# The public site key (tpk_...). It belongs in the page's code and is not a secret.
SITE_KEY = os.getenv("TENSORPASS_SITE_KEY", "")

# Your domain when you deploy, such as shop.example. Several are separated by commas.
DOMAINS = [domain.strip() for domain in os.getenv("SITE_DOMAINS", "").split(",") if domain.strip()]

# The MCP server refuses other hosts and other sites' pages, which stops DNS rebinding attacks.
security = TransportSecuritySettings(
    allowed_hosts=["localhost:*", "127.0.0.1:*", *DOMAINS],
    allowed_origins=["http://localhost:*", "http://127.0.0.1:*", *(f"https://{domain}" for domain in DOMAINS)],
)

# Stateless with JSON answers: no session to store, so the app can run on several workers.
mcp_app = mcp.streamable_http_app(
    streamable_http_path="/api/mcp", stateless_http=True, json_response=True, transport_security=security
)


@asynccontextmanager
async def lifespan(_: FastAPI):
    # Starlette does not run the lifespan of a mounted app, so the MCP session manager is started here.
    async with mcp.session_manager.run():
        yield


app = FastAPI(title="Camping shop with AI Connect", lifespan=lifespan)


@app.get("/", response_class=HTMLResponse)
def page() -> str:
    return PAGE.read_text(encoding="utf-8").replace("{{SITE_KEY}}", escape(SITE_KEY, quote=True))


@app.get("/api/products")
def products() -> list[catalog.Product]:
    return catalog.PRODUCTS


# Last, since a mount at the root takes every path the routes above did not.
app.mount("/", mcp_app)
