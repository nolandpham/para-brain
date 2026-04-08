import os
from pathlib import Path


class BaseConfig:
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-change-me")
    VAULT_PATH: Path = Path(os.getenv("VAULT_PATH", "./vault")).resolve()
    GIT_AUTHOR_NAME: str = os.getenv("GIT_AUTHOR_NAME", "para-brain")
    GIT_AUTHOR_EMAIL: str = os.getenv("GIT_AUTHOR_EMAIL", "para-brain@localhost")


class DevelopmentConfig(BaseConfig):
    DEBUG = True


class TestingConfig(BaseConfig):
    TESTING = True
    VAULT_PATH = Path("/tmp/para-brain-test-vault")


class ProductionConfig(BaseConfig):
    DEBUG = False


_configs = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}


def get_config() -> type[BaseConfig]:
    env = os.getenv("APP_ENV", "development")
    return _configs[env]
