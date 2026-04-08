import pytest
from pathlib import Path
from app import create_app


@pytest.fixture()
def vault(tmp_path: Path) -> Path:
    """Provision a temp vault that is a real Git repo."""
    import subprocess
    for category in ("projects", "areas", "resources", "archives"):
        (tmp_path / category).mkdir()
    subprocess.run(["git", "init"], cwd=tmp_path, capture_output=True)
    subprocess.run(["git", "config", "user.email", "test@test.com"], cwd=tmp_path, capture_output=True)
    subprocess.run(["git", "config", "user.name", "Test"], cwd=tmp_path, capture_output=True)
    return tmp_path


@pytest.fixture()
def app(vault: Path):
    flask_app = create_app()
    flask_app.config["VAULT_PATH"] = vault
    flask_app.config["TESTING"] = True
    return flask_app


@pytest.fixture()
def client(app):
    return app.test_client()
