"""Host environment detection."""

from __future__ import annotations

import os
import platform
import re
from dataclasses import dataclass
from pathlib import Path

from .runner import CommandRunner


@dataclass(frozen=True)
class HostInfo:
    os_id: str
    os_version: str
    pretty_name: str
    kernel: str
    architecture: str
    ram_gb: float
    gpu_summary: str
    shell: str
    supported: bool
    support_reason: str


def _parse_os_release(path: Path = Path("/etc/os-release")) -> dict[str, str]:
    data: dict[str, str] = {}
    if not path.exists():
        return data
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if not line or "=" not in line:
            continue
        key, value = line.split("=", 1)
        data[key] = value.strip().strip('"')
    return data


def _ram_gb() -> float:
    meminfo = Path("/proc/meminfo")
    if not meminfo.exists():
        return 0.0
    match = re.search(r"^MemTotal:\s+(\d+)\s+kB", meminfo.read_text(), re.M)
    if not match:
        return 0.0
    return round(int(match.group(1)) / 1024 / 1024, 1)


def _gpu_summary(runner: CommandRunner) -> str:
    if runner.exists("nvidia-smi"):
        result = runner.run(
            ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"],
            timeout=5,
        )
        if result.ok and result.stdout.strip():
            return "NVIDIA: " + "; ".join(line.strip() for line in result.stdout.splitlines())
    if Path("/dev/dri").exists():
        return "DRI device present; likely integrated or non-NVIDIA GPU"
    return "No GPU detected; CPU-only operation expected"


def detect_host(runner: CommandRunner) -> HostInfo:
    os_release = _parse_os_release()
    os_id = os_release.get("ID", platform.system()).lower()
    version = os_release.get("VERSION_ID", "")
    pretty_name = os_release.get("PRETTY_NAME", f"{os_id} {version}".strip())
    supported = os_id == "ubuntu" and _version_at_least(version, "24.04")
    reason = "supported Ubuntu 24.04+ host" if supported else "target platform is Ubuntu 24.04+"
    return HostInfo(
        os_id=os_id,
        os_version=version,
        pretty_name=pretty_name,
        kernel=platform.release(),
        architecture=platform.machine(),
        ram_gb=_ram_gb(),
        gpu_summary=_gpu_summary(runner),
        shell=Path(os.environ.get("SHELL", "")).name or "unknown",
        supported=supported,
        support_reason=reason,
    )


def _version_at_least(actual: str, minimum: str) -> bool:
    def parse(value: str) -> tuple[int, int]:
        parts = value.split(".")
        try:
            return int(parts[0]), int(parts[1] if len(parts) > 1 else 0)
        except ValueError:
            return (0, 0)

    return parse(actual) >= parse(minimum)
