# Workflow Commands

This file documents commands for using the installed stack after setup. These are not all `lai-dev` commands; they are practical terminal commands for day-to-day analysis.

## Ollama

Check whether the API responds:

```bash
curl http://127.0.0.1:11434/api/tags
```

List local models:

```bash
ollama list
```

Pull the default coding model:

```bash
ollama pull qwen2.5-coder:7b-instruct
```

Run a quick local prompt:

```bash
ollama run llama3.2:3b "Summarize the purpose of ripgrep in one paragraph."
```

Start Ollama manually if systemd is unavailable:

```bash
ollama serve
```

Check systemd service state:

```bash
systemctl status ollama
```

## Aider

Launch Aider with generated config:

```bash
lai-aider
```

Launch Aider with specific files:

```bash
lai-aider app/Billing/InvoiceService.php tests/Feature/Billing/InvoicePaymentTest.php
```

Launch Aider without using the alias:

```bash
aider --config ~/.config/lai-dev-env/aider.conf.yml
```

Ask for analysis only:

```text
Explain how this payment flow works. Do not edit files.
```

Ask for a constrained patch:

```text
Make the smallest safe change to add audit logging when invoice status changes to paid. Preserve behavior and update tests.
```

Review Aider changes:

```bash
git diff
```

## ripgrep

Search for payment-related code:

```bash
rg -n 'Payment|Invoice|Checkout|Billing' .
```

Search only PHP files:

```bash
rg -n --glob '*.php' 'markPaid|status\s*=' app tests
```

Show context around matches:

```bash
rg -n -C 3 'invoice.*status|status.*invoice' .
```

Search for TODO-style markers:

```bash
rg -n 'TODO|FIXME|HACK|XXX' .
```

Search while including ignored files:

```bash
rg -n --hidden --glob '!.git' 'legacy_payment_key' .
```

## fd/fdfind

Find likely payment files:

```bash
fdfind 'Payment|Invoice|Checkout|Billing' .
```

Find PHP controllers:

```bash
fdfind -e php 'Controller' app
```

Find test files:

```bash
fdfind 'Test.php$' tests
```

If your system has `fd` instead of `fdfind`, use:

```bash
fd 'Payment|Invoice|Checkout|Billing' .
```

## ctags And Vim

Generate tags:

```bash
ctags -R --fields=+niazS --extras=+q .
```

Generate tags for selected directories:

```bash
ctags -R --fields=+niazS --extras=+q app src tests
```

Open Vim:

```bash
vim app/Billing/InvoiceService.php
```

Useful Vim tag commands:

```vim
:tag InvoiceService
:tselect markPaid
```

Use `Ctrl-]` to jump to a symbol and `Ctrl-t` to return.

## Project Summary Pattern

Create a quick local summary:

```bash
printf 'Project files:\n' > /tmp/project-notes.txt
fdfind 'Payment|Invoice|Checkout|Billing' . >> /tmp/project-notes.txt
printf '\nStatus references:\n' >> /tmp/project-notes.txt
rg -n 'invoice.*status|status.*invoice|markPaid|paid|pending' app tests >> /tmp/project-notes.txt
```

Then use:

```bash
vim /tmp/project-notes.txt
```

Use the notes to construct a focused Aider or Codex prompt.

## Local Index And Semantic Search

Build a lightweight index:

```bash
lai-dev index --project .
```

Search indexed chunks by text:

```bash
lai-dev search "invoice status paid" --project .
```

Pull the optional embedding model:

```bash
ollama pull nomic-embed-text
```

Run semantic search:

```bash
lai-dev semantic-search "where invoices become paid after payment gateway callback" --project .
```

Semantic search uses local Ollama embeddings and can be slow on large repositories. Use `rg` and `fdfind` first when you already know exact terms.

## Prompt Generation

Generate a remote-model prompt:

```bash
lai-dev prompt-template \
  --project "$PWD" \
  --goal "Explain the invoice payment flow and propose a minimal audit logging patch" \
  --file app/Billing/InvoiceService.php \
  --file app/Http/Controllers/PaymentWebhookController.php \
  --observation "markPaid is the only write path found for paid status"
```

## PHP Helper Commands

Install PHP support:

```bash
lai-dev install --with-php
```

Check Composer:

```bash
composer --version
```

Run a typical PHP test filter:

```bash
composer test -- --filter InvoicePaymentTest
```

Run PHP syntax checks on changed files:

```bash
git diff --name-only -- '*.php' | xargs -r -n1 php -l
```
