"""Shell integration management."""

from __future__ import annotations

from pathlib import Path

from .config import AppConfig
from .constants import SHELL_BLOCK_END, SHELL_BLOCK_START
from .output import ok


def write_env_file(config: AppConfig) -> None:
    config.config_dir.mkdir(parents=True, exist_ok=True)
    content = "\n".join(
        [
            "# Managed by lai-dev-env.",
            f"export OLLAMA_HOST={config.ollama_host!r}",
            f"export LAI_DEV_CONFIG_DIR={str(config.config_dir)!r}",
            f"alias lai-aider='aider --config {str(config.aider_config_path)}'",
            "",
        ]
    )
    config.env_path.write_text(content, encoding="utf-8")
    ok(f"wrote shell env file: {config.env_path}")


def install_shell_block(config: AppConfig, shell_name: str) -> Path | None:
    if shell_name not in {"bash", "zsh"}:
        return None
    target = Path.home() / (".bashrc" if shell_name == "bash" else ".zshrc")
    block = "\n".join(
        [
            SHELL_BLOCK_START,
            f"[ -f {config.env_path} ] && . {config.env_path}",
            SHELL_BLOCK_END,
            "",
        ]
    )
    existing = target.read_text(encoding="utf-8", errors="replace") if target.exists() else ""
    cleaned = _remove_managed_block(existing)
    target.write_text(cleaned.rstrip() + "\n\n" + block, encoding="utf-8")
    ok(f"installed idempotent shell integration in {target}")
    return target


def _remove_managed_block(text: str) -> str:
    lines = text.splitlines()
    result: list[str] = []
    skipping = False
    for line in lines:
        if line.strip() == SHELL_BLOCK_START:
            skipping = True
            continue
        if line.strip() == SHELL_BLOCK_END:
            skipping = False
            continue
        if not skipping:
            result.append(line)
    return "\n".join(result)
