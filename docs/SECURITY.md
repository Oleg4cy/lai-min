# Security And Operational Notes

## Install Scripts

When Ollama is missing, `lai-dev install` runs the official Ollama install script through:

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

In controlled environments, review this script or install Ollama through an approved internal process before running:

```bash
lai-dev configure
lai-dev validate
```

## Local Models And Data

The default workflow sends prompts to local Ollama models through `127.0.0.1`. If you use remote models separately, verify your organization’s data-handling rules before sending source code.

## Git Safety

Generated Aider config disables auto-commits. Always inspect:

```bash
git diff
git status --short
```

before committing changes.
