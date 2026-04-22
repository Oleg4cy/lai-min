# Decisions

## Use Python For The Main CLI

Python is available by default on Ubuntu and is suitable for system orchestration, config parsing, subprocess execution, and structured validation.

The implementation uses the standard library only for runtime CLI behavior. This avoids a bootstrapping problem where the installer needs third-party Python packages before it can install prerequisites.

## Use Bash Only For Bootstrap Scripts

Bash is used for:

- `scripts/bootstrap.sh`
- `scripts/validate-local.sh`
- Example workflow scripts

System orchestration lives in Python because Python is easier to structure, test, and maintain for non-trivial logic.

## Use `argparse` Instead Of Click Or Typer

Click and Typer are good CLI libraries, but they add dependencies. This project prioritizes reliable bootstrap on a fresh local machine. `argparse` is sufficient for the command shape and avoids dependency installation before the CLI can run.

## Target Ubuntu 24.04+

Ubuntu 24.04+ is the supported path because the requested target profile explicitly uses Ubuntu 24.04+. Other distributions may work, but package names and service behavior are not guaranteed.

When the host is unsupported, the tool reports the mismatch and continues best-effort instead of pretending full support.

## Avoid VS Code Dependencies

The target user uses Vim. The application does not install VS Code extensions, generate VS Code settings, or assume editor integration beyond terminal tools and ctags.

## Choose Ollama As The Local Model Runtime

Ollama provides a practical CLI and local HTTP API. It is widely used for local development workflows and integrates with Aider through model names like `ollama/<model>`.

The installer uses the official Ollama install script when Ollama is missing. Security-sensitive organizations should install Ollama through their approved package process and then use `lai-dev configure` and `lai-dev validate`.

## Choose Aider As The AI Editing Tool

Aider is terminal-native and Git-aware. It fits a Vim workflow because it can be launched from a repository without changing editors.

Auto-commits are disabled in generated config. This decision favors explicit review over automation.

## Choose ripgrep, fd, And universal-ctags

These tools provide the core non-AI analysis loop:

- `rg` finds text quickly.
- `fdfind` finds files quickly.
- `ctags` enables symbol navigation in Vim.

This keeps local investigation grounded before involving AI.

## Default Model Selection

The defaults are:

- `qwen2.5-coder:7b-instruct` for coding.
- `llama3.2:3b` for general summaries.
- `qwen2.5:1.5b-instruct` for quick low-resource tasks.

These defaults are practical starting points, not universal truths. Model availability, quality, and performance can change. If Ollama does not provide one of these names in the future, configure a replacement and document it locally.

## Idempotency Strategy

The application is designed to be safely rerun:

- Existing apt packages are not reinstalled manually.
- Existing Ollama and Aider executables are detected.
- Existing models are not pulled again if listed by Ollama.
- Managed config files are overwritten intentionally.
- Shell profile integration replaces a bounded managed block.

The tool does not try to own arbitrary user shell configuration.

## What Was Intentionally Left Out

### Full Semantic Indexing Database

The first version does not install a vector database or build a persistent semantic index. That would require more project-specific choices around embeddings, storage, chunking, invalidation, and privacy boundaries.

The current stack supports practical large-codebase analysis through search, tags, local models, and prompt templates.

### Language Server Installation

Language servers are intentionally not part of the default setup. LSP choices are language-specific and can conflict with project conventions. Vim users can add LSP tooling separately.

### Remote AI Provider Configuration

The stack is local-first. Prompt generation is included for Codex or Claude, but cloud credentials are not configured by this application.

### Automatic Git Commits

Aider auto-commits are disabled. The developer should inspect diffs, run tests, and commit manually.

## Assumptions

- The user can run `sudo apt-get` for system packages.
- The user is on Ubuntu 24.04+ or accepts best-effort behavior.
- The user wants Vim/CLI workflows, not VS Code.
- The local machine has enough RAM for at least one small Ollama model.
- The user will review AI-generated code before committing.

These are engineering assumptions. They are documented so maintainers can change them deliberately.
