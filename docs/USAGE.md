# Usage

## General Usage

This section describes normal operation. A concrete worked example appears later in this file.

### Install The CLI

From the repository root:

```bash
./scripts/bootstrap.sh
```

This installs the package in editable mode with:

```bash
python3 -m pip install --user --editable .
```

If `lai-dev` is not found after bootstrapping, ensure `~/.local/bin` is in `PATH`.

### Run The Full Installer

```bash
lai-dev install
```

The installer will:

1. Detect the host environment.
2. Install missing apt packages.
3. Install Ollama if missing.
4. Try to start the Ollama service.
5. Pull configured local models.
6. Install Aider.
7. Generate config files.
8. Add shell integration.
9. Validate the result.

For PHP-heavy workstations:

```bash
lai-dev install --with-php
```

To install tools but skip model downloads:

```bash
lai-dev install --skip-models
```

This is useful when network bandwidth is limited or you want to choose models later.

### Configure Without Installing Packages

```bash
lai-dev configure
```

This writes:

```text
~/.config/lai-dev-env/config.ini
~/.config/lai-dev-env/aider.conf.yml
~/.config/lai-dev-env/env.sh
```

It also installs a managed block in `.bashrc` or `.zshrc` unless disabled.

Override models:

```bash
lai-dev configure \
  --code-model qwen2.5-coder:7b-instruct \
  --general-model llama3.2:3b \
  --fast-model qwen2.5:1.5b-instruct
```

Use a different Ollama endpoint:

```bash
lai-dev configure --ollama-host http://127.0.0.1:11434
```

Skip shell profile edits:

```bash
lai-dev configure --no-shell-integration
```

### Validate

Run:

```bash
lai-dev validate
```

Validation checks executables, config files, Ollama API reachability, models, Aider presence, and shell integration.

For deeper checks:

```bash
lai-dev doctor --deep
```

Deep mode may run slower Aider connectivity tests.

### Check Status

```bash
lai-dev status
```

This prints host information, RAM, GPU summary, shell, Ollama state, installed models, and Aider state.

### List Models

```bash
lai-dev list-models
```

This prints configured model roles, whether each model is installed, and why each model is included.

### Print Workflow Commands

```bash
lai-dev usage-example
```

This prints practical commands for searching code, finding files, generating tags, checking Ollama, and launching Aider.

### Generate Prompt Skeletons

```bash
lai-dev prompt-template \
  --project /work/my-app \
  --goal "Find the invoice status transition and propose audit logging" \
  --file app/Billing/InvoiceService.php \
  --file app/Http/Controllers/PaymentWebhookController.php \
  --observation "markPaid is called from the payment webhook" \
  --observation "Tests exist under tests/Feature/Billing"
```

The output is a structured English prompt suitable for Codex or Claude.

### Build A Local Index

```bash
lai-dev index --project .
```

Search the generated index:

```bash
lai-dev search "invoice status paid" --project .
```

Optional semantic search requires the embedding model:

```bash
ollama pull nomic-embed-text
lai-dev semantic-search "where invoices become paid after gateway callback" --project .
```

The semantic command uses local Ollama embeddings. It is useful for concept searches but can be slow on large repositories.

### Daily Workflow

A practical daily workflow is:

1. Use `fdfind` to identify likely files.
2. Use `rg` to find exact references.
3. Generate `ctags` for Vim navigation.
4. Inspect code manually in Vim.
5. Use `lai-aider` only after selecting relevant files and constraints.
6. Run tests.
7. Use `lai-dev prompt-template` when escalating a focused question to a stronger remote model.

### Logs

Logs are stored in:

```text
~/.local/state/lai-dev-env/logs/lai-dev.log
```

Inspect this file when a command fails.

## Worked Example

Scenario: You are assigned to inspect a large PHP application and determine where invoice status changes from `pending` to `paid`.

### Step 1: Validate Your Local Stack

```bash
lai-dev validate
```

If validation reports missing models:

```bash
ollama pull qwen2.5-coder:7b-instruct
ollama pull llama3.2:3b
ollama pull qwen2.5:1.5b-instruct
```

If Ollama is not running:

```bash
sudo systemctl enable --now ollama
```

### Step 2: Enter The Project

```bash
cd ~/work/billing-platform
```

### Step 3: Find Likely Files

```bash
fdfind 'Invoice|Payment|Checkout|Billing' .
```

Possible output:

```text
app/Billing/InvoiceService.php
app/Billing/PaymentGateway.php
app/Http/Controllers/PaymentWebhookController.php
tests/Feature/Billing/InvoicePaymentTest.php
```

### Step 4: Search For Status Transitions

```bash
rg -n 'invoice.*status|status.*invoice|markPaid|paid|pending|failed' app tests
```

Focus on function names and files that appear repeatedly.

### Step 5: Generate Tags For Vim

```bash
ctags -R --fields=+niazS --extras=+q app tests
vim app/Billing/InvoiceService.php
```

Use `Ctrl-]` on symbols such as `markPaid`, `PaymentWebhookController`, or `Invoice`.

### Step 6: Ask Aider A Focused Local Question

Launch Aider with the local model:

```bash
lai-aider app/Billing/InvoiceService.php app/Http/Controllers/PaymentWebhookController.php tests/Feature/Billing/InvoicePaymentTest.php
```

Prompt:

```text
Explain the current invoice payment flow. Identify exactly where invoice status changes to paid. Do not edit files yet.
```

If the explanation matches your manual inspection, ask for a patch:

```text
Add minimal audit logging when an invoice changes to paid. Preserve behavior. Update or add tests only for the new audit logging behavior.
```

### Step 7: Review And Test

Inspect the diff:

```bash
git diff
```

Run relevant tests:

```bash
composer test -- --filter InvoicePaymentTest
```

If the repository uses another test command, use that instead.

### Step 8: Escalate With A Structured Prompt If Needed

If local model output is weak, generate a prompt:

```bash
lai-dev prompt-template \
  --project "$PWD" \
  --goal "Identify invoice status transition and design minimal audit logging patch" \
  --file app/Billing/InvoiceService.php \
  --file app/Http/Controllers/PaymentWebhookController.php \
  --file tests/Feature/Billing/InvoicePaymentTest.php \
  --observation "InvoiceService::markPaid changes status from pending to paid" \
  --observation "PaymentWebhookController handles gateway callbacks" \
  --observation "Tests cover successful payment webhook processing"
```

Send the generated prompt to Codex or Claude with the relevant files.
