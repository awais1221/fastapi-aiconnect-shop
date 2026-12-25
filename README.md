# AI Connect with a FastAPI backend

A small camping shop in Python with an AI chat built on [AI Connect](https://github.com/tensorpass/aiconnect).
The chat reads the shop's products through an MCP server inside the FastAPI app. Each answer runs on the
visitor's own AI account, so the backend holds no AI provider key and never calls a model.

## How it works

1. FastAPI serves the page, which loads `<aiconnect-chat>` from a script tag. There is no JavaScript build.
2. The visitor connects their AI account in the chat.
3. When the model needs product data, the page calls `search_products` or `get_product` at `/api/mcp`.
4. Python runs the tool and returns the products. The visitor's model writes the answer.

## Run it

You need Python 3.11 or later.

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS and Linux
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://localhost:8000 and connect your AI in the chat.

## Settings

Both are optional environment variables.

| Variable | What it does |
| --- | --- |
| `TENSORPASS_SITE_KEY` | Your public [site key](https://tensorpass.app/docs/quickstart/site-key) (`tpk_...`), which turns on free answers for visitors. |
| `SITE_DOMAINS` | Your domain when you deploy, such as `shop.example`. Without it, the MCP server answers only on localhost. |

## Files

| File | What it does |
| --- | --- |
| `app/catalog.py` | The products and the search |
| `app/tools.py` | The MCP tools the model can call |
| `app/main.py` | The FastAPI app, with the MCP server mounted at `/api/mcp` |
| `app/index.html` | The page and the chat |
| `tests/test_app.py` | Tests that call the app over HTTP |

## What I learned connecting the two

- **Start the MCP session manager yourself.** Starlette does not run the lifespan of a mounted app, so `main.py`
  runs `mcp.session_manager.run()` in FastAPI's own lifespan.
- **Set the allowed hosts before you deploy.** The MCP server refuses any host that is not on its list with a 421.
- **Return a dict from a tool.** AI Connect 0.1.27 can give the model a typed list, text or number twice
  ([#1338](https://github.com/tensorpass/aiconnect/issues/1338)).
- **Stateless mode is enough for read only tools.** The server keeps no sessions.

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```
