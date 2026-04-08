from mcp.server import Server
from mcp.types import Tool, TextContent
from pathlib import Path
from config import BaseConfig
from app.services import vault_service


def register(server: Server, config: type[BaseConfig]) -> None:
    """Register note-related MCP tools onto the server."""

    @server.list_tools()
    async def list_tools() -> list[Tool]:
        return [
            Tool(
                name="create_note",
                description="Create a new Markdown note in the PARA vault.",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "category": {"type": "string", "enum": ["projects", "areas", "resources", "archives"]},
                        "title": {"type": "string"},
                        "content": {"type": "string"},
                        "tags": {"type": "array", "items": {"type": "string"}},
                    },
                    "required": ["category", "title"],
                },
            ),
            Tool(
                name="list_notes",
                description="List all notes in the PARA vault.",
                inputSchema={"type": "object", "properties": {}},
            ),
        ]

    @server.call_tool()
    async def call_tool(name: str, arguments: dict) -> list[TextContent]:
        vault_path = Path(config.VAULT_PATH)
        if name == "create_note":
            note = vault_service.create_note(
                vault_path=vault_path,
                category=arguments["category"],
                title=arguments["title"],
                content=arguments.get("content", ""),
                tags=arguments.get("tags", []),
            )
            return [TextContent(type="text", text=f"Created: {note['path']}")]
        if name == "list_notes":
            notes = vault_service.list_notes(vault_path)
            lines = [f"- [{n['category']}] {n['name']}" for n in notes]
            return [TextContent(type="text", text="\n".join(lines) or "No notes found.")]
        raise ValueError(f"Unknown tool: {name}")
