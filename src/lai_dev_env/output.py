"""Terminal output helpers."""

from __future__ import annotations

from dataclasses import dataclass, field


def info(message: str) -> None:
    print(f"==> {message}")


def ok(message: str) -> None:
    print(f"[OK] {message}")


def warn(message: str) -> None:
    print(f"[WARN] {message}")


def error(message: str) -> None:
    print(f"[ERROR] {message}")


@dataclass
class CheckReport:
    successes: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    fixes: list[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return not self.errors

    def add_ok(self, message: str) -> None:
        self.successes.append(message)

    def add_warn(self, message: str, fix: str | None = None) -> None:
        self.warnings.append(message)
        if fix:
            self.fixes.append(fix)

    def add_error(self, message: str, fix: str | None = None) -> None:
        self.errors.append(message)
        if fix:
            self.fixes.append(fix)

    def print(self) -> None:
        for message in self.successes:
            ok(message)
        for message in self.warnings:
            warn(message)
        for message in self.errors:
            error(message)
        if self.fixes:
            print("\nSuggested fixes:")
            for fix in dict.fromkeys(self.fixes):
                print(f"  - {fix}")
        print(
            f"\nSummary: {len(self.successes)} ok, "
            f"{len(self.warnings)} warning(s), {len(self.errors)} error(s)"
        )
