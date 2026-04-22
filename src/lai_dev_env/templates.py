"""Prompt and helper templates."""

from __future__ import annotations

PROMPT_TEMPLATE = """# Task
Write a precise English prompt for Codex or Claude based on the following local findings.

# Project
{project}

# Goal
{goal}

# Relevant files
{files}

# Observations
{observations}

# Constraints
- Preserve existing behavior unless explicitly asked to change it.
- Ask for a minimal, testable patch.
- Request references to exact files and lines.
"""

USAGE_EXAMPLES = [
    ("Search text", "rg -n \"invoice status|payment\" /path/to/project"),
    ("Find files", "fdfind 'Invoice|Payment|Checkout' /path/to/project"),
    ("Generate tags", "ctags -R --fields=+niazS --extras=+q ."),
    ("Run local Aider", "lai-aider --model ollama/qwen2.5-coder:7b-instruct"),
    ("Check Ollama API", "curl http://127.0.0.1:11434/api/tags"),
    ("List local models", "ollama list"),
]
