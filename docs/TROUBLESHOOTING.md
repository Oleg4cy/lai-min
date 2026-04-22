# Troubleshooting

## First Diagnostic Commands

Run:

```bash
lai-dev status
lai-dev validate
```

For deeper checks:

```bash
lai-dev doctor --deep
```

Inspect logs:

```bash
less ~/.local/state/lai-dev-env/logs/lai-dev.log
```

## Install Failures

### `sudo` Prompts Or Permission Errors

System package installation uses `sudo apt-get`. If the user cannot use sudo, install required packages through your normal administrative path, then run:

```bash
lai-dev configure
lai-dev validate
```

### Apt Lock Errors

If apt reports a lock, another package manager process is running.

Check:

```bash
ps aux | rg 'apt|dpkg|unattended'
```

Wait for system updates to finish, then rerun:

```bash
lai-dev install
```

Do not delete apt lock files unless you understand the package-manager state.

### Package Not Found

The supported target is Ubuntu 24.04+. On other distributions, package names may differ.

Known Ubuntu package mappings:

- `ripgrep` provides `rg`.
- `fd-find` provides `fdfind`.
- `universal-ctags` provides `ctags`.

If package names differ, install equivalents manually and run `lai-dev validate`.

## PATH Problems

### `lai-dev` Not Found After Bootstrap

Ensure `~/.local/bin` is in `PATH`:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

Add it to your shell profile if needed.

### `aider` Not Found After Install

If Aider was installed with `pipx`, run:

```bash
pipx ensurepath
```

Open a new shell or source your profile:

```bash
. ~/.bashrc
```

For zsh:

```bash
. ~/.zshrc
```

## Ollama Not Starting

Check service state:

```bash
systemctl status ollama
```

Start service:

```bash
sudo systemctl enable --now ollama
```

Check API:

```bash
curl http://127.0.0.1:11434/api/tags
```

If systemd is unavailable:

```bash
ollama serve
```

Then rerun:

```bash
lai-dev validate
```

## Model Download Problems

Model downloads can fail because of network interruption, disk limits, or model name changes.

List models:

```bash
ollama list
```

Pull manually:

```bash
ollama pull qwen2.5-coder:7b-instruct
```

Check disk space:

```bash
df -h
```

If you intentionally use different models, configure them:

```bash
lai-dev configure --code-model <model> --general-model <model> --fast-model <model>
```

Then validate:

```bash
lai-dev validate
```

## Aider Connection Problems

Check generated config:

```bash
cat ~/.config/lai-dev-env/aider.conf.yml
```

Check Ollama model availability:

```bash
ollama list
```

Run Aider explicitly:

```bash
aider --config ~/.config/lai-dev-env/aider.conf.yml
```

If the local model is too slow or fails to respond, configure a smaller coding model:

```bash
lai-dev configure --code-model qwen2.5:1.5b-instruct
ollama pull qwen2.5:1.5b-instruct
```

This may reduce quality but improves responsiveness on constrained machines.

## Shell Profile Issues

The managed shell block is bounded by:

```bash
# >>> lai-dev-env >>>
# <<< lai-dev-env <<<
```

Recreate shell integration:

```bash
lai-dev configure
```

Skip shell modification:

```bash
lai-dev configure --no-shell-integration
```

Manual source line:

```bash
[ -f ~/.config/lai-dev-env/env.sh ] && . ~/.config/lai-dev-env/env.sh
```

## CPU-Only Machines

CPU-only operation is supported but slower. Use focused prompts and smaller context.

Practical adjustments:

- Prefer the fast model for summaries.
- Use `rg` and `fdfind` to reduce context before prompting.
- Ask Aider to analyze selected files only.
- Avoid sending entire large directories to a local model.

Example smaller model configuration:

```bash
lai-dev configure --code-model qwen2.5:1.5b-instruct
ollama pull qwen2.5:1.5b-instruct
```

## Permission Issues In Config Directories

Config files should be owned by the user:

```bash
ls -la ~/.config/lai-dev-env
```

If files are root-owned because a command was run with `sudo`, fix ownership:

```bash
sudo chown -R "$USER:$USER" ~/.config/lai-dev-env ~/.local/state/lai-dev-env
```

Then rerun:

```bash
lai-dev configure
```

## Safe Recovery

The safest recovery sequence is:

```bash
lai-dev configure
lai-dev validate
```

If models are missing:

```bash
lai-dev list-models
ollama pull <missing-model>
```

If Aider is missing:

```bash
pipx install aider-chat
```

If apt packages are missing:

```bash
lai-dev install --skip-models
```
