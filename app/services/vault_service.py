from pathlib import Path
from typing import Any
from datetime import date
import subprocess


def check_vault_health(vault_path: Path) -> tuple[bool, str]:
    """Check that vault_path exists and is a Git repository.

    Returns:
        A tuple of (is_healthy, detail_message).
    """
    if not vault_path.is_dir():
        return False, f"Vault directory not found: {vault_path}"
    result = subprocess.run(
        ["git", "-C", str(vault_path), "rev-parse", "--is-inside-work-tree"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        return False, f"Vault is not a Git repository: {vault_path}"
    return True, "ok"


def list_notes(vault_path: Path) -> list[dict[str, Any]]:
    """Return metadata for all notes in the vault.

    Returns:
        List of note metadata dicts.
    """
    notes = []
    for md_file in vault_path.rglob("*.md"):
        relative = md_file.relative_to(vault_path)
        parts = relative.parts
        category = parts[0] if len(parts) > 1 else "uncategorized"
        notes.append({"path": str(relative), "category": category, "name": md_file.stem})
    return notes


def create_note(
    vault_path: Path,
    category: str,
    title: str,
    content: str = "",
    tags: list[str] | None = None,
) -> dict[str, Any]:
    """Create a new Markdown note under the given PARA category.

    Args:
        vault_path: Root path of the vault.
        category: One of projects, areas, resources, archives.
        title: Human-readable note title.
        content: Markdown body (optional).
        tags: List of tag strings (optional).

    Returns:
        Metadata dict for the created note.
    """
    from slugify import slugify

    slug = slugify(title)
    note_dir = vault_path / category / slug
    note_dir.mkdir(parents=True, exist_ok=True)
    note_path = note_dir / "note.md"

    today = date.today().isoformat()
    tags_str = ", ".join(tags or [])
    front_matter = f"---\ntitle: \"{title}\"\ntags: [{tags_str}]\ncreated: {today}\nupdated: {today}\n---\n\n"
    note_path.write_text(front_matter + content, encoding="utf-8")

    from app.services import git_service
    git_service.commit(vault_path, f"add: {category}/{slug}")

    return {"path": str(note_path.relative_to(vault_path)), "category": category, "slug": slug}


def save_idea(
    vault_path: Path,
    title: str,
    body: str = "",
    tags: list[str] | None = None,
) -> dict[str, Any]:
    """Save a spontaneous idea as a Markdown note under vault/resources/ideas/.

    Args:
        vault_path: Root path of the vault.
        title: Idea title. Must not be empty.
        body: Markdown body (optional).
        tags: List of tag strings (optional).

    Returns:
        Metadata dict with path of the created note.

    Raises:
        ValueError: If title is empty or missing.
    """
    from slugify import slugify

    if not title or not title.strip():
        raise ValueError("title không được để trống")

    today = date.today().strftime("%Y%m%d")
    slug = f"{today}-{slugify(title)}"
    note_dir = vault_path / "resources" / "ideas" / slug
    note_dir.mkdir(parents=True, exist_ok=True)
    note_path = note_dir / "note.md"

    today_iso = date.today().isoformat()
    tags_str = ", ".join(tags or [])
    front_matter = f"---\ntitle: \"{title.strip()}\"\ntags: [{tags_str}]\ncreated: {today_iso}\nupdated: {today_iso}\n---\n\n"
    note_path.write_text(front_matter + body, encoding="utf-8")

    from app.services import git_service
    git_service.commit(vault_path, f"idea: {slug}")

    return {"path": str(note_path.relative_to(vault_path))}
