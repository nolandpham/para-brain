from mcp.server import Server
from mcp.types import Tool, TextContent
from pathlib import Path
from config import BaseConfig
from app.services import vault_service


def register(server: Server, config: type[BaseConfig]) -> None:
    """Register search-related MCP tools onto the server."""

    @server.list_tools()
    async def list_tools() -> list[Tool]:
        return [
            Tool(
                name="search_notes",
                description="Full-text search across all notes in the PARA vault.",
                inputSchema={
                    "type": "object",
                    "properties": {"query": {"type": "string"}},
                    "required": ["query"],
                },
            )
        ]

    @server.call_tool()
    async def call_tool(name: str, arguments: dict) -> list[TextContent]:
        if name == "search_notes":
            vault_path = Path(config.VAULT_PATH)
            results = _search(vault_path, arguments["query"])
            if not results:
                return [TextContent(type="text", text="No results found.")]
            lines = [f"- {r['path']}: {r['excerpt']}" for r in results]
            return [TextContent(type="text", text="\n".join(lines))]
        raise ValueError(f"Unknown tool: {name}")


def _search(vault_path: Path, query: str) -> list[dict]:
    results = []
    for md_file in vault_path.rglob("*.md"):
        text = md_file.read_text(encoding="utf-8")
        if query.lower() in text.lower():
            idx = text.lower().find(query.lower())
            excerpt = text[max(0, idx - 40): idx + 80].replace("\n", " ").strip()
            results.append({"path": str(md_file.relative_to(vault_path)), "excerpt": excerpt})
    return results
