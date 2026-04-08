from pathlib import Path
from datetime import date
from app.services import vault_service


def test_save_idea_minimal(vault: Path):
    result = vault_service.save_idea(vault, title="Học Rust")
    note_path = vault / result["path"]
    assert note_path.exists()
    text = note_path.read_text()
    assert 'title: "Học Rust"' in text
    assert "tags: []" in text
    assert f"created: {date.today().isoformat()}" in text


def test_save_idea_full(vault: Path):
    result = vault_service.save_idea(
        vault,
        title="Viết blog",
        body="Bắt đầu từ những chủ đề nhỏ",
        tags=["writing", "blog"],
    )
    text = (vault / result["path"]).read_text()
    assert 'title: "Viết blog"' in text
    assert "writing" in text
    assert "blog" in text
    assert "Bắt đầu từ những chủ đề nhỏ" in text


def test_save_idea_git_commit(vault: Path):
    import subprocess
    vault_service.save_idea(vault, title="Ý tưởng Git")
    log = subprocess.run(
        ["git", "-C", str(vault), "log", "--oneline", "-1"],
        capture_output=True, text=True,
    ).stdout
    assert "idea:" in log


def test_save_idea_empty_title(vault: Path):
    import pytest
    with pytest.raises(ValueError, match="title không được để trống"):
        vault_service.save_idea(vault, title="")


def test_save_idea_slug_format(vault: Path):
    today = date.today().strftime("%Y%m%d")
    result = vault_service.save_idea(vault, title="Test Slug Format")
    folder = result["path"].split("/")[2]  # resources/ideas/<folder>/note.md
    assert folder.startswith(today)
    assert "test-slug-format" in folder
