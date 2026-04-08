from pathlib import Path
from app.services import vault_service, git_service


def test_check_vault_health_ok(vault: Path):
    ok, detail = vault_service.check_vault_health(vault)
    assert ok
    assert detail == "ok"


def test_check_vault_health_missing_dir(tmp_path: Path):
    ok, detail = vault_service.check_vault_health(tmp_path / "nonexistent")
    assert not ok


def test_check_vault_health_not_git(tmp_path: Path):
    ok, detail = vault_service.check_vault_health(tmp_path)
    assert not ok


def test_create_note(vault: Path):
    note = vault_service.create_note(vault, "projects", "My First Project", content="Hello")
    note_path = vault / note["path"]
    assert note_path.exists()
    text = note_path.read_text()
    assert "My First Project" in text
    assert "Hello" in text


def test_list_notes(vault: Path):
    vault_service.create_note(vault, "areas", "Health")
    notes = vault_service.list_notes(vault)
    assert any(n["category"] == "areas" for n in notes)
