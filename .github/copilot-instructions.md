# Copilot Instructions — para-brain

## Project Overview

**para-brain** is a personal knowledge management (PKM) system whose **primary interface is an MCP server** — it exposes the user's PARA vault as tools and resources for AI assistants (e.g., Claude, Copilot). A secondary Flask dashboard provides a human-facing management UI.

Knowledge lives entirely as plain Markdown files on disk, versioned with Git. There is no external database for content.

## Architecture

```
para-brain/
├── vault/                  # The PARA knowledge vault (user-owned Markdown files)
│   ├── projects/           # Active projects with a deadline or goal
│   ├── areas/              # Ongoing responsibilities (no end date)
│   ├── resources/          # Reference material and topics of interest
│   └── archives/           # Completed or inactive items
├── mcp_server/             # MCP server (primary interface)
│   ├── __init__.py
│   ├── server.py           # MCP server entry point — registers all tools & resources
│   ├── tools/              # One module per MCP tool group
│   └── resources/          # MCP resource definitions
├── app/                    # Flask dashboard (secondary, management UI only)
│   ├── __init__.py         # App factory (create_app)
│   ├── routes/             # Blueprint modules — one file per domain
│   └── services/           # Shared business logic consumed by both MCP and Flask
├── tests/                  # pytest test suite
├── config.py               # Environment-based config classes
└── run.py                  # Entry point
```

### Key design decisions

- **MCP server is the primary interface** — the Flask dashboard is secondary. All core vault logic lives in `app/services/` and is shared by both.
- **No database for content** — all notes are `.md` files in `vault/`. The filesystem *is* the database.
- **Git as version history** — `vault/` is a Git repo. All writes go through `app/services/git_service.py`, which commits after each mutation.
- **Flask app factory** — `create_app(config)` in `app/__init__.py`, config selected via `FLASK_ENV`.
- **Service layer is shared** — both MCP tools and Flask routes delegate to `app/services/`. Neither contains business logic or direct file I/O.

## PARA Method Conventions

- A note belongs to exactly one PARA category; its path encodes the category: `vault/projects/<slug>/note.md`.
- Notes use YAML front matter:
  ```yaml
  ---
  title: "Note title"
  tags: [tag1, tag2]
  created: 2025-01-01
  updated: 2025-01-01
  ---
  ```
- **Slugs** are lowercase, hyphen-separated, derived from the note title.
- Moving a note between PARA categories is a first-class operation in `app/services/vault.py` and must be committed as a Git rename.

## MCP Server Conventions

- The MCP server is implemented using the **Python MCP SDK** (`modelcontextprotocol`).
- All MCP tools are registered in `mcp_server/server.py` via the SDK's decorator pattern.
- Tool implementations live in `mcp_server/tools/` — one module per logical group (e.g., `notes.py`, `search.py`, `git.py`).
- Tools must call `app/services/` — never touch the vault or Git directly.
- Tool names use `snake_case` and are descriptive: `create_note`, `move_note`, `search_notes`.

## Environments

| Environment | Purpose | Vault location |
|---|---|---|
| `development` | Local development, hot-reload, verbose logging | `./vault` (local) |
| `testing` | pytest runs — isolated, no side effects | `tmp_path` fixture |
| `production` | Deployed server, real user vault | configurable via `VAULT_PATH` |

Environment is selected via the `APP_ENV` variable (not `FLASK_ENV`). Config classes in `config.py` map to each environment.

## Development Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run the MCP server (development)
APP_ENV=development python -m mcp_server.server

# Run the Flask dashboard (development)
APP_ENV=development flask run --debug

# Run all tests
pytest

# Run a single test file
pytest tests/services/test_vault.py

# Run a single test by name
pytest tests/services/test_vault.py::test_create_note

# Lint
flake8 mcp_server/ app/ tests/
```

## Environment Variables

| Variable | Purpose | Default |
|---|---|---|
| `APP_ENV` | `development` / `testing` / `production` | `development` |
| `VAULT_PATH` | Absolute path to the `vault/` directory | `./vault` |
| `SECRET_KEY` | Flask secret key | required in production |

## Testing Conventions

- Tests mirror the source structure (e.g., `tests/services/test_vault.py`, `tests/mcp_server/test_notes_tool.py`).
- `tests/conftest.py` provides fixtures for the Flask test client and a **temporary vault directory** using `tmp_path`.
- Tests must never read from or write to the real `vault/` directory.
- Test the service layer directly (not only through HTTP or MCP tool calls) for business logic coverage.
- MCP tool tests use the SDK's test utilities to invoke tools without a live server.

## Docker

The project ships two Docker targets in a single multi-stage `Dockerfile`:

| Stage | Purpose |
|---|---|
| `development` | Mounts `vault/` as a volume, hot-reload via `watchdog`, debug logging |
| `production` | Slim image, no dev dependencies, `vault/` must be mounted at runtime |

```dockerfile
# Build development image
docker build --target development -t para-brain:dev .

# Build production image
docker build --target production -t para-brain:prod .

# Run MCP server (production), mounting an external vault
docker run -p 8000:8000 \
  -v /path/to/your/vault:/vault \
  -e VAULT_PATH=/vault \
  -e SECRET_KEY=your-secret \
  para-brain:prod
```

`docker-compose.yml` defines two services:
- `mcp` — the MCP server (primary, exposed on port `8000`)
- `dashboard` — the Flask management UI (exposed on port `5000`)

Both services share the same `vault/` volume mount. The `vault/` directory must be a Git repository before the container starts — Git identity (`user.name`, `user.email`) is configured via environment variables `GIT_AUTHOR_NAME` and `GIT_AUTHOR_EMAIL`.

### Health Check

Both services expose `GET /health` returning `{"status": "ok", "vault": "<VAULT_PATH>"}`. Docker health checks poll this endpoint:

```dockerfile
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD curl -f http://localhost:${PORT:-8000}/health || exit 1
```

The health check also verifies the vault directory is accessible and is a valid Git repo. It returns `503` if either condition fails.

## Code Conventions

- All code and comments are written in **English**.
- Type hints are required on all function signatures.
- Docstrings follow Google style.
- Vault mutations only happen inside `app/services/vault.py`.
- Git operations are isolated to `app/services/git_service.py`.
