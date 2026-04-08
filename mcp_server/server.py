from mcp.server import Server
from mcp.server.sse import SseServerTransport
from starlette.applications import Starlette
from starlette.routing import Route, Mount
from starlette.requests import Request
from starlette.responses import JSONResponse
from pathlib import Path
import os
import uvicorn

from config import get_config
from mcp_server.tools import notes, search

config = get_config()
server = Server("para-brain")

# Register tool modules
notes.register(server, config)
search.register(server, config)


async def health(request: Request) -> JSONResponse:
    vault_path = Path(config.VAULT_PATH)
    if not vault_path.is_dir():
        return JSONResponse({"status": "error", "detail": "vault not found"}, status_code=503)
    return JSONResponse({"status": "ok", "vault": str(vault_path)})


def create_app() -> Starlette:
    sse = SseServerTransport("/messages/")

    async def handle_sse(request: Request):
        async with sse.connect_sse(request.scope, request.receive, request._send) as streams:
            await server.run(streams[0], streams[1], server.create_initialization_options())

    return Starlette(
        routes=[
            Route("/health", health),
            Route("/sse", endpoint=handle_sse),
            Mount("/messages/", app=sse.handle_post_message),
        ]
    )


app = create_app()

if __name__ == "__main__":
    port = int(os.getenv("MCP_PORT", "8000"))
    uvicorn.run("mcp_server.server:app", host="0.0.0.0", port=port, reload=os.getenv("APP_ENV") == "development")
