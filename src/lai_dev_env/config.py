"""Configuration loading and writing."""

from __future__ import annotations

import configparser
import os
from dataclasses import dataclass
from pathlib import Path

from .constants import DEFAULT_MODELS, DEFAULT_OLLAMA_HOST, default_config_dir


@dataclass(frozen=True)
class AppConfig:
    config_dir: Path
    ollama_host: str
    code_model: str
    general_model: str
    fast_model: str
    embedding_model: str
    shell_integration: bool
    php_helpers: bool

    @property
    def path(self) -> Path:
        return self.config_dir / "config.ini"

    @property
    def aider_config_path(self) -> Path:
        return self.config_dir / "aider.conf.yml"

    @property
    def env_path(self) -> Path:
        return self.config_dir / "env.sh"


def default_config(home: Path | None = None) -> AppConfig:
    home = home or Path.home()
    return AppConfig(
        config_dir=Path(os.environ.get("LAI_DEV_CONFIG_DIR", default_config_dir(home))),
        ollama_host=os.environ.get("OLLAMA_HOST", DEFAULT_OLLAMA_HOST),
        code_model=os.environ.get("LAI_DEV_CODE_MODEL", DEFAULT_MODELS["code"]["name"]),
        general_model=os.environ.get("LAI_DEV_GENERAL_MODEL", DEFAULT_MODELS["general"]["name"]),
        fast_model=os.environ.get("LAI_DEV_FAST_MODEL", DEFAULT_MODELS["fast"]["name"]),
        embedding_model=os.environ.get("LAI_DEV_EMBEDDING_MODEL", DEFAULT_MODELS["embedding"]["name"]),
        shell_integration=True,
        php_helpers=False,
    )


def load_config(home: Path | None = None) -> AppConfig:
    base = default_config(home)
    if not base.path.exists():
        return base

    parser = configparser.ConfigParser()
    parser.read(base.path)
    return AppConfig(
        config_dir=base.config_dir,
        ollama_host=parser.get("ollama", "host", fallback=base.ollama_host),
        code_model=parser.get("models", "code", fallback=base.code_model),
        general_model=parser.get("models", "general", fallback=base.general_model),
        fast_model=parser.get("models", "fast", fallback=base.fast_model),
        embedding_model=parser.get("models", "embedding", fallback=base.embedding_model),
        shell_integration=parser.getboolean("shell", "integration", fallback=True),
        php_helpers=parser.getboolean("features", "php_helpers", fallback=False),
    )


def write_config(config: AppConfig) -> None:
    config.config_dir.mkdir(parents=True, exist_ok=True)
    parser = configparser.ConfigParser()
    parser["ollama"] = {"host": config.ollama_host}
    parser["models"] = {
        "code": config.code_model,
        "general": config.general_model,
        "fast": config.fast_model,
        "embedding": config.embedding_model,
    }
    parser["shell"] = {"integration": str(config.shell_integration).lower()}
    parser["features"] = {"php_helpers": str(config.php_helpers).lower()}
    with config.path.open("w", encoding="utf-8") as fh:
        parser.write(fh)
