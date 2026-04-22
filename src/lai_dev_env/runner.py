"""Command execution primitives."""

from __future__ import annotations

import logging
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping, Sequence

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class CommandResult:
    argv: Sequence[str]
    returncode: int
    stdout: str
    stderr: str

    @property
    def ok(self) -> bool:
        return self.returncode == 0


class CommandRunner:
    def __init__(self, dry_run: bool = False) -> None:
        self.dry_run = dry_run

    def exists(self, executable: str) -> bool:
        return shutil.which(executable) is not None

    def which(self, executable: str) -> str | None:
        return shutil.which(executable)

    def run(
        self,
        argv: Sequence[str],
        *,
        check: bool = False,
        cwd: Path | None = None,
        env: Mapping[str, str] | None = None,
        input_text: str | None = None,
        timeout: int | None = None,
    ) -> CommandResult:
        rendered = " ".join(argv)
        if self.dry_run:
            log.info("[dry-run] %s", rendered)
            return CommandResult(argv=argv, returncode=0, stdout="", stderr="")

        log.debug("running command: %s", rendered)
        completed = subprocess.run(
            list(argv),
            cwd=str(cwd) if cwd else None,
            env=dict(env) if env else None,
            input=input_text,
            text=True,
            capture_output=True,
            timeout=timeout,
        )
        result = CommandResult(
            argv=argv,
            returncode=completed.returncode,
            stdout=completed.stdout,
            stderr=completed.stderr,
        )
        if check and not result.ok:
            raise RuntimeError(
                f"Command failed ({result.returncode}): {rendered}\n"
                f"stdout:\n{result.stdout}\n"
                f"stderr:\n{result.stderr}"
            )
        return result
