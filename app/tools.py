"""The MCP server: the tools the visitor's own AI model may call to read the shop's data."""

from typing import Annotated, Any

from mcp.server import MCPServer
from mcp.types import ToolAnnotations
from pydantic import Field

from . import catalog

READ_ONLY = ToolAnnotations(readOnlyHint=True, openWorldHint=False)

mcp = MCPServer("camping-shop", version="0.1.0")


# Both tools return a dict. AI Connect 0.1.27 gave the model a typed list, text or number twice, and a dict once:
# https://github.com/tensorpass/aiconnect/issues/1338
@mcp.tool(annotations=READ_ONLY)
def search_products(
    query: Annotated[str, Field(description="Words to look for, such as 'warm sleeping bag'. Empty lists all.")] = "",
    max_price_usd: Annotated[float | None, Field(description="Highest price in US dollars.", ge=0)] = None,
    in_stock_only: Annotated[bool, Field(description="Leave out products that are sold out.")] = False,
) -> dict[str, Any]:
    """Search the shop's products by words, price and stock."""
    products = catalog.search_products(query, max_price_usd, in_stock_only)
    return {"count": len(products), "products": products}


@mcp.tool(annotations=READ_ONLY)
def get_product(
    product_id: Annotated[str, Field(description="The id of a product that search_products returned.")],
) -> dict[str, Any]:
    """Read one product's price, stock and description by its id."""
    product = catalog.get_product(product_id)
    return {"found": product is not None, "product": product}
