# Application Commands

## Global Options

### `--version`

Print the CLI version.

```bash
lai-dev --version
```

### `--dry-run`

Print planned commands without executing command-runner operations.

```bash
lai-dev --dry-run install
```

This is most useful for inspecting high-level behavior. It does not simulate every external system state.

### `--verbose`

Enable verbose logging to the terminal and detailed logs in the log file.

```bash
lai-dev --verbose validate
```

## `install`

Install required packages, Ollama, Aider, configured models, config files, and shell integration.

```bash
lai-dev install
```

Options:

- `--with-php`: install optional PHP packages.
- `--skip-models`: skip `ollama pull`.
- `--no-shell-integration`: do not modify `.bashrc` or `.zshrc`.

Examples:

```bash
lai-dev install --with-php
lai-dev install --skip-models
lai-dev install --no-shell-integration
```

Expected behavior:

- Prints host information.
- Installs missing apt packages.
- Installs Ollama if needed.
- Pulls models unless skipped.
- Installs Aider if needed.
- Writes config.
- Runs validation.

Use this command on a fresh machine.

## `configure`

Generate or refresh configuration files.

```bash
lai-dev configure
```

Options:

- `--code-model MODEL`: set the coding model.
- `--general-model MODEL`: set the general model.
- `--fast-model MODEL`: set the fast model.
- `--embedding-model MODEL`: set the embedding model used by `semantic-search`.
- `--ollama-host URL`: set the Ollama API URL.
- `--with-php`: enable PHP helper defaults.
- `--no-shell-integration`: skip shell profile modification.

Examples:

```bash
lai-dev configure --code-model qwen2.5-coder:7b-instruct
lai-dev configure --ollama-host http://127.0.0.1:11434
lai-dev configure --no-shell-integration
```

Use this command after changing model choices or moving Ollama to another endpoint.

## `validate`

Run standard validation checks.

```bash
lai-dev validate
```

Checks:

- Host support.
- RAM warnings.
- Required executables.
- Config files.
- Ollama executable.
- Ollama API.
- Configured models.
- Aider executable.
- Shell integration.

Expected output includes `[OK]`, `[WARN]`, `[ERROR]`, and suggested fixes.

Use this after installation, after system upgrades, or before starting a large task.

## `doctor`

Run validation with optional deeper checks.

```bash
lai-dev doctor
lai-dev doctor --deep
```

Options:

- `--deep`: run slower smoke tests, including Aider connectivity.

Use this when normal validation passes but the stack still behaves incorrectly.

## `status`

Print current state.

```bash
lai-dev status
```

Output includes:

- Host name and version.
- Kernel.
- Architecture.
- RAM.
- GPU summary.
- Shell.
- Ollama installed/running state.
- Ollama version.
- Installed models.
- Aider installed state.
- Config path.

Use this for a quick operational summary.

## `update`

Update installed components where practical.

```bash
lai-dev update
```

Behavior:

- Ensures required apt packages are installed.
- Tries to upgrade Aider through `pipx` or `pip`.
- Pulls configured Ollama models.

This command does not remove old models.

## `show-config`

Print effective configuration.

```bash
lai-dev show-config
```

Output includes:

- Config directory.
- Config file path.
- Ollama host.
- Code model.
- General model.
- Fast model.
- Aider config path.
- Env file path.
- Shell integration flag.
- PHP helper flag.

Use this when debugging environment variable or config precedence issues.

## `list-models`

List configured models, their purpose, recommended RAM, and installed state.

```bash
lai-dev list-models
```

Use this to understand which local models are expected and which are missing.

## `usage-example`

Print daily workflow commands for the installed stack.

```bash
lai-dev usage-example
```

Examples include `rg`, `fdfind`, `ctags`, `curl`, `ollama list`, and `lai-aider`.

Use this when starting work in a new repository.

## `prompt-template`

Generate a structured English prompt for Codex or Claude based on local findings.

```bash
lai-dev prompt-template \
  --project . \
  --goal "Find where invoice status changes" \
  --file app/Billing/InvoiceService.php \
  --observation "markPaid changes status to paid"
```

Arguments:

- `--project PATH`: project path, default `.`.
- `--goal TEXT`: required task goal.
- `--file PATH`: relevant file, repeatable.
- `--observation TEXT`: local finding, repeatable.

Use this after local search and manual inspection have produced concrete context.

## `index`

Build a lightweight JSONL text index under `.lai-dev/index/text-index.jsonl`.

```bash
lai-dev index --project .
```

Options:

- `--project PATH`: repository path, default `.`.
- `--chunk-lines N`: number of lines per chunk, default `80`.
- `--max-file-bytes N`: skip larger files, default `500000`.

Use this before `lai-dev search` or `lai-dev semantic-search`.

## `search`

Search the generated text index with simple term scoring.

```bash
lai-dev search "invoice status paid" --project .
```

This is not a replacement for `rg`; it is useful when you want chunk-level snippets from a prebuilt index.

## `semantic-search`

Search the generated index using Ollama embeddings.

```bash
ollama pull nomic-embed-text
lai-dev index --project .
lai-dev semantic-search "where invoices become paid after gateway callback" --project .
```

This command uses Ollama's documented `/api/embed` endpoint. It computes embeddings on demand, so it can be slow on large indexes. Start with a small repository or use a focused `--project` path.
