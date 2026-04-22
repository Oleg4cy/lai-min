# Configuration

## Config Directory

Default:

```text
~/.config/lai-dev-env
```

Override:

```bash
export LAI_DEV_CONFIG_DIR=/custom/path
```

## Files

### `config.ini`

Path:

```text
~/.config/lai-dev-env/config.ini
```

Example:

```ini
[ollama]
host = http://127.0.0.1:11434

[models]
code = qwen2.5-coder:7b-instruct
general = llama3.2:3b
fast = qwen2.5:1.5b-instruct
embedding = nomic-embed-text

[shell]
integration = true

[features]
php_helpers = false
```

Sections:

- `[ollama]`: local Ollama API endpoint.
- `[models]`: configured model roles.
- `[shell]`: shell integration preference.
- `[features]`: optional feature flags.

### `aider.conf.yml`

Path:

```text
~/.config/lai-dev-env/aider.conf.yml
```

Generated default:

```yaml
model: ollama/qwen2.5-coder:7b-instruct
weak-model: null
auto-commits: false
dirty-commits: false
analytics-disable: true
show-model-warnings: false
```

The model value is generated from the configured code model.

### `env.sh`

Path:

```text
~/.config/lai-dev-env/env.sh
```

Generated content includes:

```bash
export OLLAMA_HOST='http://127.0.0.1:11434'
export LAI_DEV_CONFIG_DIR='/home/user/.config/lai-dev-env'
alias lai-aider='aider --config /home/user/.config/lai-dev-env/aider.conf.yml'
```

This file is sourced from `.bashrc` or `.zshrc` when shell integration is enabled.

## Environment Variables

### `LAI_DEV_CONFIG_DIR`

Overrides the config directory.

```bash
export LAI_DEV_CONFIG_DIR="$HOME/.config/lai-dev-env"
```

### `OLLAMA_HOST`

Overrides the Ollama host before config is loaded or when sourced through `env.sh`.

```bash
export OLLAMA_HOST="http://127.0.0.1:11434"
```

### `LAI_DEV_CODE_MODEL`

Overrides the default code model before config is created.

```bash
export LAI_DEV_CODE_MODEL="qwen2.5-coder:7b-instruct"
```

### `LAI_DEV_GENERAL_MODEL`

Overrides the default general model before config is created.

```bash
export LAI_DEV_GENERAL_MODEL="llama3.2:3b"
```

### `LAI_DEV_FAST_MODEL`

Overrides the default fast model before config is created.

```bash
export LAI_DEV_FAST_MODEL="qwen2.5:1.5b-instruct"
```

## Override Behavior

Effective config is built in this order:

1. Built-in defaults.
2. Environment variables.
3. Existing `config.ini`.
4. Explicit `lai-dev configure` options.

If `config.ini` exists, it normally controls the effective configuration. Use `lai-dev configure` to persist changes.

## Shell Integration

Managed block:

```bash
# >>> lai-dev-env >>>
[ -f /home/user/.config/lai-dev-env/env.sh ] && . /home/user/.config/lai-dev-env/env.sh
# <<< lai-dev-env <<<
```

The block is replaced on each configure run. This prevents duplicates.

Disable shell profile edits:

```bash
lai-dev configure --no-shell-integration
```

Manually source config:

```bash
. ~/.config/lai-dev-env/env.sh
```

## Model Defaults

Default code model:

```text
qwen2.5-coder:7b-instruct
```

Default general model:

```text
llama3.2:3b
```

Default fast model:

```text
qwen2.5:1.5b-instruct
```

Default embedding model:

```text
nomic-embed-text
```

Change model choices:

```bash
lai-dev configure --code-model <model> --general-model <model> --fast-model <model> --embedding-model <model>
```

Pull changed models:

```bash
ollama pull <model>
```

Validate:

```bash
lai-dev validate
```

## Logs

Default log file:

```text
~/.local/state/lai-dev-env/logs/lai-dev.log
```

Verbose mode:

```bash
lai-dev --verbose validate
```
