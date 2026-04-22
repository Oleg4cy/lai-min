"""APT and user package installation."""

from __future__ import annotations

from .constants import OPTIONAL_PHP_PACKAGES, REQUIRED_PACKAGES
from .output import info, ok, warn
from .runner import CommandRunner


class PackageInstaller:
    def __init__(self, runner: CommandRunner) -> None:
        self.runner = runner

    def install_system_packages(self, *, include_php: bool = False, assume_yes: bool = True) -> None:
        packages = list(REQUIRED_PACKAGES)
        if include_php:
            packages.extend(OPTIONAL_PHP_PACKAGES)

        missing = [pkg for pkg in packages if not self._apt_package_installed(pkg)]
        if not missing:
            ok("required apt packages already installed")
            return

        info("updating apt metadata")
        self.runner.run(["sudo", "apt-get", "update"], check=True)
        command = ["sudo", "apt-get", "install"]
        if assume_yes:
            command.append("-y")
        command.extend(missing)
        info("installing apt packages: " + ", ".join(missing))
        self.runner.run(command, check=True)

        if self.runner.exists("fdfind") and not self.runner.exists("fd"):
            warn("Ubuntu installs fd as fdfind; lai-dev will use either fd or fdfind")

    def _apt_package_installed(self, package: str) -> bool:
        result = self.runner.run(["dpkg-query", "-W", "-f=${Status}", package])
        return result.ok and "install ok installed" in result.stdout
