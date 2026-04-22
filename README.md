# lai-dev-env

`lai-dev-env` is a local-first CLI application for installing, configuring, validating, and documenting a Vim-oriented developer environment for large-project code analysis and AI-assisted workflows on Linux.

The tool targets Ubuntu 24.04+ workstations and focuses on command-line workflows instead of VS Code. It installs and connects a practical stack:

- Ollama for local model serving.
- Aider for AI-assisted repository editing through the terminal.
- ripgrep for fast text search.
- fd/fdfind for fast file discovery.
- universal-ctags for code navigation from Vim.
- Optional PHP tooling for PHP-heavy repositories.
- Prompt-generation helpers for Codex or Claude when a stronger remote model is needed.

## Who This Is For

This repository is for developers who:

- Work primarily in Vim.
- Analyze large repositories from the terminal.
- Need repeatable local setup across machines.
- Want local semantic assistance without making VS Code part of the workflow.
- Want a documented, maintainable bootstrap path rather than a one-off shell script.

## Quick Start

Clone the repository, install the CLI in editable mode, then run the installer:

```bash
git clone <this-repo-url> lai-dev-env
cd lai-dev-env
./scripts/bootstrap.sh
lai-dev install
```

For PHP-heavy projects:

```bash
lai-dev install --with-php
```

Validate the installation:

```bash
lai-dev validate
lai-dev doctor --deep
```

Print daily workflow commands:

```bash
lai-dev usage-example
```

## Repository Layout

```text
.
├── configs/                  Example generated configuration files
├── docs/                     Detailed user and maintainer documentation
├── examples/                 Practical project-analysis examples
├── scripts/                  Bootstrap and local validation helpers
├── src/lai_dev_env/          Python CLI application source
├── LICENSE
├── pyproject.toml
└── README.md
```

## Main Commands

- `lai-dev install` installs packages, Ollama, Aider, models, and configuration.
- `lai-dev configure` writes config files and shell integration.
- `lai-dev validate` checks the installation.
- `lai-dev doctor --deep` runs slower smoke tests.
- `lai-dev status` prints current state.
- `lai-dev update` updates installed components where practical.
- `lai-dev show-config` prints effective configuration.
- `lai-dev list-models` explains configured and installed models.
- `lai-dev usage-example` prints real workflow commands.
- `lai-dev prompt-template` generates a structured English prompt skeleton.
- `lai-dev index`, `lai-dev search`, and `lai-dev semantic-search` provide local repository indexing helpers.

## Documentation

- [Architecture](docs/ARCHITECTURE.md) explains the application internals.
- [Stack](docs/STACK.md) explains the tools and model choices.
- [Usage](docs/USAGE.md) explains installation and daily operation.
- [Commands](docs/COMMANDS.md) documents every app command.
- [Workflow Commands](docs/WORKFLOW_COMMANDS.md) lists practical commands after setup.
- [Troubleshooting](docs/TROUBLESHOOTING.md) covers common failures and recovery.
- [Example Session](docs/EXAMPLE_SESSION.md) shows a realistic end-to-end codebase task.
- [Config](docs/CONFIG.md) documents config files and environment variables.
- [Decisions](docs/DECISIONS.md) records implementation decisions and assumptions.

## Important Notes

The installer uses `sudo apt-get` for system packages and the official Ollama install script when Ollama is missing. Review commands before running in production-controlled environments.

The application is idempotent by design. Re-running `install` or `configure` rewrites managed config files and replaces the managed shell block instead of appending duplicates.

This project does not configure VS Code and does not depend on VS Code extensions.
