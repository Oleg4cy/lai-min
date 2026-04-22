# Stack

## Overview

The stack is designed for local, CLI-first codebase analysis on Ubuntu 24.04+ with Vim as the editor. It avoids VS Code-specific components and prioritizes tools that work well in terminal sessions, SSH sessions, tmux, and Git-controlled repositories.

The main components are:

- Ollama for serving local language models.
- Aider for AI-assisted code editing from the terminal.
- ripgrep for high-performance text search.
- fd/fdfind for file discovery.
- universal-ctags for symbol navigation.
- Optional PHP tools for PHP-heavy projects.
- Python helper scripts and prompt templates for repeatable workflows.
- A lightweight JSONL repository index with optional Ollama embedding search.

## Why Ollama

Ollama provides a local API and CLI for running language models on the developer machine. In this stack, Ollama is responsible for:

- Hosting local models.
- Providing a local HTTP API at `http://127.0.0.1:11434`.
- Allowing Aider and other tools to target local models without a cloud API key.
- Making model management explicit through `ollama pull`, `ollama list`, and `ollama run`.

Ollama is not a replacement for a stronger remote model in all cases. Local models can be slower and less capable, especially on CPU-only machines. The stack treats local models as practical assistants for quick summaries, repository exploration, and small patches.

## Why Aider

Aider is a terminal-based AI pair-programming tool. It works with Git repositories and can edit files based on chat instructions.

In this stack, Aider is used because:

- It is CLI-first.
- It works from a normal shell and Vim workflow.
- It can use local Ollama models.
- It can be launched from inside a repository after local search has identified relevant files.

The generated config disables auto-commits. This is intentional because large-project analysis often requires manual review before committing. The developer remains responsible for inspecting diffs and running tests.

## Why ripgrep

`ripgrep` (`rg`) is the default text-search tool because it is fast, respects `.gitignore` by default, and supports useful code-search flags.

Typical uses:

```bash
rg -n "PaymentWebhook|markPaid|invoice status" .
rg -n --glob '*.php' 'status\s*=' app tests
rg -n -C 3 'TODO|FIXME|HACK' .
```

For large repositories, ripgrep is usually the first tool to reduce the search space before asking an AI model for help.

## Why fd/fdfind

Ubuntu packages `fd` as `fdfind`. Some machines also have a `fd` symlink. The validator accepts either.

`fd` is useful for finding files by name:

```bash
fdfind 'Invoice|Payment|Checkout' .
fdfind -e php 'Controller|Service' app
```

It is faster and friendlier than many `find` invocations for daily use.

## Why universal-ctags

`ctags` builds a symbol index that Vim can use for jump-to-definition style navigation.

Example:

```bash
ctags -R --fields=+niazS --extras=+q .
vim src/Billing/InvoiceService.php
```

Inside Vim, common commands include:

- `Ctrl-]` to jump to a tag.
- `Ctrl-t` to jump back.
- `:tag SymbolName` to jump to a symbol.
- `:tselect SymbolName` to choose among matches.

ctags is not semantic analysis in the LSP sense, but it is robust, fast, and works in simple terminal environments.

## Recommended Models

### `qwen2.5-coder:7b-instruct`

Role: default coding model.

This model is selected as the default Aider model because it is code-oriented and still practical on many local machines. It is a reasonable starting point for code explanation, small patch generation, and structured reasoning over snippets.

Recommended RAM: 12 GB or more.

### `llama3.2:3b`

Role: general-purpose assistant model.

This model is included for summaries, explanations, and general text tasks where a coding-specialized model is not necessary.

Recommended RAM: 8 GB or more.

### `qwen2.5:1.5b-instruct`

Role: fast lightweight model.

This model is included for quick summarization, task cleanup, and low-latency experiments on modest machines.

Recommended RAM: 6 GB or more.

## Resource Considerations

Local model performance depends on:

- RAM capacity.
- CPU generation.
- GPU availability.
- GPU VRAM.
- Model quantization used by Ollama.
- Repository size and prompt length.

On CPU-only machines, expect slower generation. For very large tasks, use local tools to extract focused context first, then send a concise prompt to Aider or a stronger remote model.

## Vim Fit

The stack fits Vim because it does not require editor-specific plugins:

- Use `rg` to locate code.
- Use `fdfind` to locate files.
- Use `ctags` for navigation.
- Use Vim quickfix with grep output if desired.
- Use terminal Aider after identifying relevant files.
- Use generated prompt templates when escalating to Codex or Claude.

## Limitations

Local models can hallucinate, miss cross-file implications, or produce patches that compile but do not preserve product behavior. This stack mitigates those risks by emphasizing:

- Local search before AI prompting.
- Explicit file lists.
- Validation checks.
- Manual diff review.
- Tests after changes.

The stack does not install or configure a full language server suite. That is intentional. LSP tooling varies heavily by language and project, while the included tools are broadly useful across repositories.

## Optional Semantic Search

`lai-dev index` builds a local JSONL chunk index under `.lai-dev/index/text-index.jsonl`.

`lai-dev semantic-search` uses Ollama embeddings to rank indexed chunks by similarity to a natural-language query. The implementation uses Ollama's documented `/api/embed` endpoint. Official API reference: <https://github.com/ollama/ollama/blob/main/docs/api.md>.

This semantic path is intentionally optional because embedding every chunk in a large repository can be slow on CPU-only machines. For exact identifiers, `rg` remains the better first tool.
