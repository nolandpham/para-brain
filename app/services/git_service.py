from pathlib import Path
import subprocess
import os


def _git(vault_path: Path, *args: str) -> subprocess.CompletedProcess:
    env = {
        **os.environ,
        "GIT_AUTHOR_NAME": os.getenv("GIT_AUTHOR_NAME", "para-brain"),
        "GIT_AUTHOR_EMAIL": os.getenv("GIT_AUTHOR_EMAIL", "para-brain@localhost"),
        "GIT_COMMITTER_NAME": os.getenv("GIT_AUTHOR_NAME", "para-brain"),
        "GIT_COMMITTER_EMAIL": os.getenv("GIT_AUTHOR_EMAIL", "para-brain@localhost"),
    }
    return subprocess.run(
        ["git", "-C", str(vault_path), *args],
        capture_output=True,
        text=True,
        env=env,
    )


def commit(vault_path: Path, message: str) -> None:
    """Stage all changes in vault_path and create a Git commit.

    Args:
        vault_path: Root path of the vault Git repository.
        message: Commit message.
    """
    _git(vault_path, "add", "-A")
    _git(vault_path, "commit", "-m", message)


def init(vault_path: Path) -> None:
    """Initialize a Git repository at vault_path if not already one.

    Args:
        vault_path: Directory to initialize as a Git repo.
    """
    vault_path.mkdir(parents=True, exist_ok=True)
    _git(vault_path, "init")
