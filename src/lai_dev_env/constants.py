"""Project constants and defaults."""

from __future__ import annotations

from pathlib import Path

APP_NAME = "lai-dev"
APP_DIR_NAME = "lai-dev-env"
DEFAULT_OLLAMA_HOST = "http://127.0.0.1:11434"

DEFAULT_MODELS = {
    "code": {
        "name": "qwen2.5-coder:7b-instruct",
        "purpose": "Default coding model for Aider and local code reasoning.",
        "min_ram_gb": 12,
    },
    "general": {
        "name": "llama3.2:3b",
        "purpose": "General-purpose local assistant model for explanations and summaries.",
        "min_ram_gb": 8,
    },
    "fast": {
        "name": "qwen2.5:1.5b-instruct",
        "purpose": "Lightweight model for quick summarization on modest machines.",
        "min_ram_gb": 6,
    },
    "embedding": {
        "name": "nomic-embed-text",
        "purpose": "Embedding model for optional local semantic repository search.",
        "min_ram_gb": 8,
    },
}

REQUIRED_PACKAGES = [
    "curl",
    "git",
    "python3",
    "python3-pip",
    "python3-venv",
    "pipx",
    "ripgrep",
    "fd-find",
    "universal-ctags",
]

OPTIONAL_PHP_PACKAGES = [
    "php-cli",
    "php-mbstring",
    "php-xml",
    "composer",
]

SHELL_BLOCK_START = "# >>> lai-dev-env >>>"
SHELL_BLOCK_END = "# <<< lai-dev-env <<<"


def default_config_dir(home: Path) -> Path:
    return home / ".config" / APP_DIR_NAME


def default_log_dir(home: Path) -> Path:
    return home / ".local" / "state" / APP_DIR_NAME / "logs"
