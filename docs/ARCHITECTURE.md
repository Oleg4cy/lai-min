# Architecture

## Purpose

`lai-dev-env` is a Python CLI that automates a local developer workstation setup for large-project analysis and AI-assisted code work. The application is intentionally split into small modules so installation, configuration, validation, and user-facing workflow helpers can evolve independently.

The CLI is not a generic configuration-management system. It is a focused bootstrapper for a specific stack: Ubuntu 24.04+, Vim/CLI workflows, Ollama, Aider, ripgrep, fd/fdfind, universal-ctags, and optional PHP helpers.

## Entry Point

The command line entry point is declared in `pyproject.toml`:

```toml
[project.scripts]
lai-dev = "lai_dev_env.cli:main"
```

The implementation lives in `src/lai_dev_env/cli.py`. It uses Python `argparse` rather than an external CLI framework. This keeps the bootstrap path simple on fresh Ubuntu machines and avoids requiring third-party Python libraries before installation can even begin.

## Module Responsibilities

### `cli.py`

`cli.py` builds the parser, dispatches commands, wires together managers, handles top-level exceptions, and returns process exit codes.

It owns command orchestration only. It does not directly implement apt logic, Ollama API logic, shell profile editing, or validation internals.

### `config.py`

`config.py` defines the `AppConfig` dataclass and handles reading/writing `config.ini`.

Configuration defaults are resolved in this order:

1. Hard-coded practical defaults.
2. Environment variables such as `OLLAMA_HOST` and `LAI_DEV_CODE_MODEL`.
3. Existing `~/.config/lai-dev-env/config.ini` values.
4. Explicit CLI overrides passed to `configure`.

The default config directory is `~/.config/lai-dev-env`, unless `LAI_DEV_CONFIG_DIR` is set.

### `constants.py`

`constants.py` centralizes package names, default model names, managed shell block markers, and default paths.

Keeping these values in one place prevents command modules and docs from drifting as the stack changes.

### `environment.py`

`environment.py` detects:

- OS identity and version from `/etc/os-release`.
- Kernel and architecture from `platform`.
- RAM from `/proc/meminfo`.
- GPU availability from `nvidia-smi` or `/dev/dri`.
- Current shell from `$SHELL`.

The supported target is Ubuntu 24.04+. Other Linux distributions are reported clearly as best-effort and unsupported.

### `runner.py`

`runner.py` wraps process execution. It captures stdout/stderr, supports dry-run mode, supports timeouts, and centralizes command logging.

All system-mutating modules use `CommandRunner` instead of open-coded `subprocess.run`. This makes behavior easier to test and reason about.

### `packages.py`

`packages.py` owns apt package installation. It checks existing package state with `dpkg-query` and only installs missing packages. This is part of the idempotency model.

Required packages are:

- `curl`
- `git`
- `python3`
- `python3-pip`
- `python3-venv`
- `pipx`
- `ripgrep`
- `fd-find`
- `universal-ctags`

Optional PHP packages are:

- `php-cli`
- `php-mbstring`
- `php-xml`
- `composer`

### `ollama.py`

`ollama.py` owns Ollama installation checks, service startup attempts, API availability checks, model listing, and model pulling.

The API check uses `GET /api/tags` against the configured host, defaulting to `http://127.0.0.1:11434`.

The installer uses the official install script only if `ollama` is missing:

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

This is a documented operational decision. Security-sensitive environments may prefer to install Ollama through an internally reviewed package path and then run `lai-dev configure` and `lai-dev validate`.

### `aider.py`

`aider.py` installs `aider-chat` and writes an Aider config file pointing at the local Ollama coding model.

The generated config disables auto-commits by default:

```yaml
model: ollama/qwen2.5-coder:7b-instruct
weak-model: null
auto-commits: false
dirty-commits: false
analytics-disable: true
show-model-warnings: false
```

Disabling auto-commits preserves explicit developer control over Git history.

### `shell.py`

`shell.py` writes:

- `~/.config/lai-dev-env/env.sh`
- An idempotent managed block in `.bashrc` or `.zshrc`

The managed block is bounded by:

```bash
# >>> lai-dev-env >>>
# <<< lai-dev-env <<<
```

Before writing, the code removes any previous managed block. This prevents duplicate profile lines across repeated runs.

### `validator.py`

`validator.py` implements `validate` and `doctor` behavior. It reports successes, warnings, errors, and suggested fixes.

Checks include:

- Host support.
- RAM suitability.
- Executable availability.
- Config file presence.
- Aider config presence.
- Ollama executable availability.
- Ollama API reachability.
- Configured model presence.
- Aider executable availability.
- Optional deep Aider smoke test.
- Shell env file and shell profile integration.

### `workflows.py` and `templates.py`

These modules provide daily workflow examples and prompt-generation templates. They do not mutate system state.

## Command Flow

### `install`

The install flow is:

1. Load existing or default config.
2. Persist selected feature flags such as `--with-php`.
3. Detect the host and print a summary.
4. Install missing apt packages.
5. Install Ollama if missing.
6. Try to ensure Ollama is running.
7. Pull configured models unless `--skip-models` is set.
8. Install Aider if missing.
9. Run the same config generation path as `configure`.
10. Run validation.

### `configure`

The configure flow is:

1. Merge CLI overrides with existing config.
2. Write `config.ini`.
3. Write `aider.conf.yml`.
4. Write `env.sh`.
5. Update `.bashrc` or `.zshrc` with an idempotent managed block unless disabled.

### `validate`

The validation flow checks local state without intentionally installing or updating anything.

If errors are found, the CLI exits non-zero and prints remediation commands.

### `doctor --deep`

Deep doctor mode includes slower connectivity checks. In the current implementation, that includes an Aider smoke test using the configured local Ollama model.

## Idempotency

The application uses several idempotency mechanisms:

- Apt packages are checked with `dpkg-query` before installation.
- Ollama installation is skipped if `ollama` is already in `PATH`.
- Model pulling is skipped for models already returned by Ollama.
- Managed config files are overwritten with known content.
- Shell integration removes the previous managed block before writing a new one.
- Aider installation is skipped when `aider` is already in `PATH`.

The tool does not attempt to manage files it did not create, except for adding/removing the bounded shell integration block in `.bashrc` or `.zshrc`.

## Failure Handling

Top-level command failures are caught in `cli.py`, printed to stderr, and accompanied by the log file location.

Validation failures are represented as structured reports with:

- Successes.
- Warnings.
- Errors.
- Suggested fixes.

Warnings do not fail the command. Errors fail validation.

## Logs

Logs are written under:

```text
~/.local/state/lai-dev-env/logs/lai-dev.log
```

Normal terminal output is concise. The log file contains command-level details useful for debugging.

## Configuration Storage

The default configuration files are:

```text
~/.config/lai-dev-env/config.ini
~/.config/lai-dev-env/aider.conf.yml
~/.config/lai-dev-env/env.sh
```

The config directory can be overridden with:

```bash
export LAI_DEV_CONFIG_DIR=/custom/path
```

## Model Setup

The default model roles are:

- `code`: `qwen2.5-coder:7b-instruct`
- `general`: `llama3.2:3b`
- `fast`: `qwen2.5:1.5b-instruct`

The application pulls these through `ollama pull`. The selected defaults are practical for modest local machines, but model availability and performance depend on Ollama and hardware. If a model name changes upstream, validation will report it missing and the user can override the model in config.

## Aider Integration

Aider is configured to use the local Ollama model through a model string of the form:

```text
ollama/<model-name>
```

The generated shell alias is:

```bash
alias lai-aider='aider --config ~/.config/lai-dev-env/aider.conf.yml'
```

The alias keeps normal Aider usage short while preserving explicit config.

## Extension Points

Practical extension points include:

- Add a new optional language package group in `constants.py` and `packages.py`.
- Add model profiles in `constants.py`.
- Add validator checks in `validator.py`.
- Add command examples in `templates.py`.
- Add new subcommands in `cli.py`.

Keep extensions narrow and preserve idempotency.
