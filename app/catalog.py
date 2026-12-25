"""The shop's products and the search over them. The web page and the AI chat both read from here."""

from typing import TypedDict


class Product(TypedDict):
    id: str
    name: str
    category: str
    price_usd: float
    in_stock: bool
    description: str


PRODUCTS: list[Product] = [
    {"id": "trail-tent", "name": "Trail Tent 2P", "category": "tents", "price_usd": 149.0, "in_stock": True,
     "description": "Two person tent for three seasons. Weighs 1.9 kg and packs small for hiking."},
    {"id": "family-tent", "name": "Family Tent 5P", "category": "tents", "price_usd": 289.0, "in_stock": False,
     "description": "Five person tent with a tall main room and a covered porch."},
    {"id": "summer-bag", "name": "Summer Sleeping Bag", "category": "sleeping bags", "price_usd": 45.0,
     "in_stock": True, "description": "Light sleeping bag for warm nights down to 10 C."},
    {"id": "winter-bag", "name": "Winter Sleeping Bag", "category": "sleeping bags", "price_usd": 129.0,
     "in_stock": True, "description": "Warm sleeping bag for cold nights down to -10 C."},
    {"id": "gas-stove", "name": "Pocket Gas Stove", "category": "cooking", "price_usd": 32.0, "in_stock": True,
     "description": "Folding stove that boils a litre of water in four minutes. Gas sold separately."},
    {"id": "head-torch", "name": "Rechargeable Head Torch", "category": "lighting", "price_usd": 27.5,
     "in_stock": True, "description": "350 lumen head torch, waterproof, charged over USB-C."},
]


def search_products(query: str = "", max_price_usd: float | None = None, in_stock_only: bool = False) -> list[Product]:
    """Products that contain any word of the query, best match first. An empty query matches everything."""
    # "tents" should also find "tent", so a plural s is dropped from each word.
    words = [word.removesuffix("s") for word in query.lower().split()]
    found: list[tuple[int, Product]] = []
    for product in PRODUCTS:
        text = f"{product['name']} {product['category']} {product['description']}".lower()
        score = sum(word in text for word in words)
        if words and score == 0:
            continue
        if max_price_usd is not None and product["price_usd"] > max_price_usd:
            continue
        if in_stock_only and not product["in_stock"]:
            continue
        found.append((score, product))
    found.sort(key=lambda item: item[0], reverse=True)
    return [product for _, product in found]


def get_product(product_id: str) -> Product | None:
    return next((product for product in PRODUCTS if product["id"] == product_id), None)
