"""Aider installation and configuration."""

from __future__ import annotations

from pathlib import Path

from .config import AppConfig
from .output import info, ok, warn
from .runner import CommandRunner


class AiderManager:
    def __init__(self, runner: CommandRunner, config: AppConfig) -> None:
        self.runner = runner
        self.config = config

    def install(self) -> None:
        if self.runner.exists("aider"):
            ok("aider executable already installed")
            return
        if self.runner.exists("pipx"):
            info("installing aider-chat with pipx")
            self.runner.run(["pipx", "install", "aider-chat"], check=True)
            self.runner.run(["pipx", "ensurepath"], check=False)
            return
        info("installing aider-chat with python3 -m pip --user")
        self.runner.run(["python3", "-m", "pip", "install", "--user", "aider-chat"], check=True)

    def write_config(self) -> None:
        self.config.config_dir.mkdir(parents=True, exist_ok=True)
        content = "\n".join(
            [
                "# Managed by lai-dev-env. Safe to edit; rerun configure to restore defaults.",
                f"model: ollama/{self.config.code_model}",
                "weak-model: null",
                "auto-commits: false",
                "dirty-commits: false",
                "analytics-disable: true",
                "show-model-warnings: false",
                "",
            ]
        )
        self.config.aider_config_path.write_text(content, encoding="utf-8")
        ok(f"wrote Aider config: {self.config.aider_config_path}")

    def smoke_test(self, project_dir: Path | None = None) -> bool:
        if not self.runner.exists("aider"):
            warn("cannot test Aider because executable is missing")
            return False
        cwd = project_dir or Path.cwd()
        result = self.runner.run(
            [
                "aider",
                "--config",
                str(self.config.aider_config_path),
                "--model",
                f"ollama/{self.config.code_model}",
                "--message",
                "Reply with exactly: ok",
                "--yes",
                "--no-auto-commits",
            ],
            cwd=cwd,
            timeout=90,
        )
        return result.ok
