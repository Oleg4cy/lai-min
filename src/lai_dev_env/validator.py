"""Validation and doctor checks."""

from __future__ import annotations

import os
from pathlib import Path

from .aider import AiderManager
from .config import AppConfig
from .constants import REQUIRED_PACKAGES, SHELL_BLOCK_START
from .environment import detect_host
from .ollama import OllamaManager
from .output import CheckReport
from .runner import CommandRunner


class Validator:
    def __init__(self, runner: CommandRunner, config: AppConfig) -> None:
        self.runner = runner
        self.config = config

    def validate(self, *, deep: bool = False) -> CheckReport:
        report = CheckReport()
        host = detect_host(self.runner)
        if host.supported:
            report.add_ok(f"host supported: {host.pretty_name}")
        else:
            report.add_warn(
                f"host is {host.pretty_name}; {host.support_reason}",
                "Use Ubuntu 24.04+ for the supported path, or review package names manually.",
            )
        if host.ram_gb >= 12:
            report.add_ok(f"RAM available: {host.ram_gb} GB")
        elif host.ram_gb >= 8:
            report.add_warn(
                f"RAM available: {host.ram_gb} GB; 7B models may be slow",
                "Use the configured fast model for quick summaries or choose smaller Ollama models.",
            )
        else:
            report.add_warn(
                f"RAM available: {host.ram_gb} GB; local coding models may be impractical",
                "Configure smaller models in ~/.config/lai-dev-env/config.ini.",
            )

        self._check_executables(report)
        self._check_config(report)
        self._check_ollama(report)
        self._check_aider(report, deep=deep)
        self._check_shell(report, host.shell)
        return report

    def _check_executables(self, report: CheckReport) -> None:
        executable_map = {
            "python3-pip": "pip3",
            "fd-find": "fdfind",
            "universal-ctags": "ctags",
        }
        for package in REQUIRED_PACKAGES:
            executable = executable_map.get(package, package)
            if self.runner.exists(executable):
                report.add_ok(f"executable available: {executable}")
            else:
                alt_ok = executable == "fdfind" and self.runner.exists("fd")
                if alt_ok:
                    report.add_ok("executable available: fd")
                else:
                    report.add_error(
                        f"missing executable: {executable}",
                        f"Install package with: sudo apt-get install {package}",
                    )

    def _check_config(self, report: CheckReport) -> None:
        if self.config.path.exists():
            report.add_ok(f"config file exists: {self.config.path}")
        else:
            report.add_warn("config file has not been generated", "Run: lai-dev configure")
        if self.config.aider_config_path.exists():
            report.add_ok(f"Aider config exists: {self.config.aider_config_path}")
        else:
            report.add_warn("Aider config has not been generated", "Run: lai-dev configure")

    def _check_ollama(self, report: CheckReport) -> None:
        ollama = OllamaManager(self.runner, self.config)
        status = ollama.status()
        if status.installed:
            report.add_ok("ollama executable available")
        else:
            report.add_error("ollama executable missing", "Run: lai-dev install")
            return
        if status.running:
            report.add_ok(f"Ollama API reachable at {self.config.ollama_host}")
        else:
            report.add_error(
                f"Ollama API not reachable at {self.config.ollama_host}",
                "Run: sudo systemctl enable --now ollama, or run: ollama serve",
            )
        for model in [self.config.code_model, self.config.general_model, self.config.fast_model]:
            if model in status.models:
                report.add_ok(f"Ollama model present: {model}")
            else:
                report.add_warn(f"Ollama model missing: {model}", f"Run: ollama pull {model}")
        if self.config.embedding_model in status.models:
            report.add_ok(f"Ollama embedding model present: {self.config.embedding_model}")
        else:
            report.add_warn(
                f"Ollama embedding model missing: {self.config.embedding_model}",
                f"Run when semantic search is needed: ollama pull {self.config.embedding_model}",
            )

    def _check_aider(self, report: CheckReport, *, deep: bool) -> None:
        if self.runner.exists("aider"):
            report.add_ok("aider executable available")
        else:
            report.add_error("aider executable missing", "Run: pipx install aider-chat")
            return
        if deep:
            ok = AiderManager(self.runner, self.config).smoke_test()
            if ok:
                report.add_ok("Aider smoke test completed")
            else:
                report.add_warn(
                    "Aider smoke test failed or timed out",
                    "Inspect the log and run: aider --config ~/.config/lai-dev-env/aider.conf.yml",
                )

    def _check_shell(self, report: CheckReport, shell_name: str) -> None:
        if not self.config.env_path.exists():
            report.add_warn("shell env file missing", "Run: lai-dev configure")
            return
        report.add_ok(f"shell env file exists: {self.config.env_path}")
        profile = Path.home() / (".bashrc" if shell_name == "bash" else ".zshrc")
        if shell_name not in {"bash", "zsh"}:
            report.add_warn(
                f"shell integration not automatic for shell: {shell_name}",
                f"Source {self.config.env_path} from your shell profile manually.",
            )
            return
        if profile.exists() and SHELL_BLOCK_START in profile.read_text(encoding="utf-8", errors="replace"):
            report.add_ok(f"managed shell block present in {profile}")
        else:
            report.add_warn(
                f"managed shell block missing in {profile}",
                "Run: lai-dev configure --shell-integration",
            )
        if str(self.config.config_dir) != os.environ.get("LAI_DEV_CONFIG_DIR", str(self.config.config_dir)):
            report.add_warn("LAI_DEV_CONFIG_DIR differs from loaded config directory")
