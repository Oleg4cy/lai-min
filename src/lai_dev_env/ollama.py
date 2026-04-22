"""Ollama installation and model management."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass

from .config import AppConfig
from .constants import DEFAULT_MODELS
from .output import info, ok, warn
from .runner import CommandRunner


@dataclass(frozen=True)
class OllamaStatus:
    installed: bool
    running: bool
    version: str | None
    models: list[str]


class OllamaManager:
    def __init__(self, runner: CommandRunner, config: AppConfig) -> None:
        self.runner = runner
        self.config = config

    def install(self) -> None:
        if self.runner.exists("ollama"):
            ok("ollama executable already installed")
            return
        info("installing Ollama using official install script")
        self.runner.run(["sh", "-c", "curl -fsSL https://ollama.com/install.sh | sh"], check=True)

    def ensure_running(self) -> None:
        if self.api_available():
            ok("Ollama API is reachable")
            return
        if self.runner.exists("systemctl"):
            info("starting ollama service with systemd")
            self.runner.run(["sudo", "systemctl", "enable", "--now", "ollama"], check=False)
        if not self.api_available():
            warn("Ollama API is not reachable; start it with `ollama serve` or inspect `systemctl status ollama`")

    def api_available(self) -> bool:
        try:
            with urllib.request.urlopen(f"{self.config.ollama_host}/api/tags", timeout=3) as response:
                return response.status == 200
        except (urllib.error.URLError, TimeoutError, ValueError):
            return False

    def status(self) -> OllamaStatus:
        version = None
        if self.runner.exists("ollama"):
            result = self.runner.run(["ollama", "--version"])
            version = result.stdout.strip() or result.stderr.strip() or None
        return OllamaStatus(
            installed=self.runner.exists("ollama"),
            running=self.api_available(),
            version=version,
            models=self.list_models(),
        )

    def list_models(self) -> list[str]:
        try:
            with urllib.request.urlopen(f"{self.config.ollama_host}/api/tags", timeout=5) as response:
                data = json.loads(response.read().decode("utf-8"))
            return sorted(model["name"] for model in data.get("models", []) if "name" in model)
        except (urllib.error.URLError, TimeoutError, ValueError, json.JSONDecodeError):
            if self.runner.exists("ollama"):
                result = self.runner.run(["ollama", "list"])
                lines = result.stdout.splitlines()[1:]
                return sorted(line.split()[0] for line in lines if line.strip())
            return []

    def pull_models(self, *, include_fast: bool = True, include_embedding: bool = False) -> None:
        wanted = [self.config.code_model, self.config.general_model]
        if include_fast:
            wanted.append(self.config.fast_model)
        if include_embedding:
            wanted.append(self.config.embedding_model)
        present = set(self.list_models())
        for model in wanted:
            if model in present:
                ok(f"model already present: {model}")
                continue
            info(f"pulling Ollama model: {model}")
            self.runner.run(["ollama", "pull", model], check=True)

    def model_descriptions(self) -> list[tuple[str, str, int]]:
        configured = {
            self.config.code_model: DEFAULT_MODELS["code"],
            self.config.general_model: DEFAULT_MODELS["general"],
            self.config.fast_model: DEFAULT_MODELS["fast"],
            self.config.embedding_model: DEFAULT_MODELS["embedding"],
        }
        return [
            (name, meta["purpose"], int(meta["min_ram_gb"]))
            for name, meta in configured.items()
        ]
