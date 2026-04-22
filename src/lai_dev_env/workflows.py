"""Daily workflow helpers."""

from __future__ import annotations

from pathlib import Path

from .templates import PROMPT_TEMPLATE, USAGE_EXAMPLES


def print_usage_examples() -> None:
    print("Recommended workflow commands:\n")
    for title, command in USAGE_EXAMPLES:
        print(f"{title}:")
        print(f"  {command}\n")


def generate_prompt(project: Path, goal: str, files: list[str], observations: list[str]) -> str:
    return PROMPT_TEMPLATE.format(
        project=str(project),
        goal=goal,
        files="\n".join(f"- {item}" for item in files) if files else "- Not provided",
        observations="\n".join(f"- {item}" for item in observations) if observations else "- Not provided",
    )
