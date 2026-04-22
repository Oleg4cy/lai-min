# Example Session

This example follows a realistic task in a large codebase.

Task: inspect a billing application, find where invoice status changes, understand the payment flow, and prepare either a local Aider patch or a high-quality prompt for Codex or Claude.

## Starting State

The developer uses:

- Ubuntu 24.04.
- Vim.
- A large PHP repository.
- Local Ollama models.
- Aider through the terminal.

The repository is at:

```bash
~/work/acme-billing
```

## Step 1: Validate The Workstation

```bash
lai-dev validate
```

Example output:

```text
[OK] host supported: Ubuntu 24.04.2 LTS
[OK] RAM available: 31.2 GB
[OK] executable available: rg
[OK] executable available: fdfind
[OK] executable available: ctags
[OK] Ollama API reachable at http://127.0.0.1:11434
[OK] Ollama model present: qwen2.5-coder:7b-instruct
[OK] aider executable available

Summary: 18 ok, 0 warning(s), 0 error(s)
```

If validation reports warnings, resolve them before starting a long analysis session.

## Step 2: Enter The Repository

```bash
cd ~/work/acme-billing
git status --short
```

The developer confirms the working tree state before using AI-assisted editing.

## Step 3: Find Candidate Files

```bash
fdfind 'Invoice|Payment|Checkout|Billing|Webhook' .
```

Example output:

```text
app/Billing/Invoice.php
app/Billing/InvoiceService.php
app/Billing/PaymentGateway.php
app/Http/Controllers/PaymentWebhookController.php
app/Jobs/ReconcilePaymentJob.php
tests/Feature/Billing/InvoicePaymentTest.php
tests/Feature/Billing/PaymentWebhookTest.php
```

This narrows the first pass to likely billing files.

## Step 4: Search For Status Changes

```bash
rg -n 'invoice.*status|status.*invoice|markPaid|markFailed|paid|pending|failed' app tests
```

Example output:

```text
app/Billing/InvoiceService.php:44:        if ($invoice->status !== InvoiceStatus::Pending) {
app/Billing/InvoiceService.php:51:        $invoice->status = InvoiceStatus::Paid;
app/Billing/InvoiceService.php:79:        $invoice->status = InvoiceStatus::Failed;
app/Http/Controllers/PaymentWebhookController.php:38:        $this->invoiceService->markPaid($invoice, $payload);
tests/Feature/Billing/InvoicePaymentTest.php:27:        $this->assertSame(InvoiceStatus::Paid, $invoice->fresh()->status);
```

The likely transition is `InvoiceService::markPaid`.

## Step 5: Build Vim Navigation

```bash
ctags -R --fields=+niazS --extras=+q app tests
vim app/Billing/InvoiceService.php
```

Inside Vim:

```vim
:tag PaymentWebhookController
:tselect markPaid
```

The developer uses tags to move between controller, service, model, and tests.

## Step 6: Inspect Relationship Chain

Search for callers:

```bash
rg -n 'markPaid\(' app tests
```

Example output:

```text
app/Http/Controllers/PaymentWebhookController.php:38:        $this->invoiceService->markPaid($invoice, $payload);
tests/Feature/Billing/InvoicePaymentTest.php:21:        $service->markPaid($invoice, ['gateway_id' => 'gw_123']);
```

Search for route registration:

```bash
rg -n 'PaymentWebhookController|payment.*webhook|webhook' routes app
```

Example output:

```text
routes/api.php:18:Route::post('/payments/webhook', [PaymentWebhookController::class, 'store']);
```

At this point the local findings are concrete:

- Route: `POST /payments/webhook`.
- Controller: `PaymentWebhookController::store`.
- Service: `InvoiceService::markPaid`.
- Status write: `InvoiceStatus::Paid`.
- Tests: `InvoicePaymentTest` and `PaymentWebhookTest`.

## Step 7: Ask Aider For Analysis Only

```bash
lai-aider \
  app/Billing/InvoiceService.php \
  app/Http/Controllers/PaymentWebhookController.php \
  routes/api.php \
  tests/Feature/Billing/InvoicePaymentTest.php \
  tests/Feature/Billing/PaymentWebhookTest.php
```

Prompt:

```text
Explain the payment webhook flow and identify where invoice status changes to paid. Do not edit files.
```

The expected good answer should mention the route, controller, service method, and test coverage. If Aider misses these obvious facts, stop and use manual analysis or a stronger remote model with a generated prompt.

## Step 8: Request A Minimal Patch

Prompt:

```text
Add audit logging when InvoiceService changes an invoice from pending to paid. Keep the patch minimal. Preserve existing behavior. Add or update tests for the audit log. Do not change route names or payment gateway behavior.
```

After Aider edits files:

```bash
git diff
```

Review the patch manually in Vim.

## Step 9: Run Tests

```bash
composer test -- --filter InvoicePaymentTest
composer test -- --filter PaymentWebhookTest
```

If the project has a different test runner, use the repository’s documented command.

Run syntax checks for changed PHP files:

```bash
git diff --name-only -- '*.php' | xargs -r -n1 php -l
```

## Step 10: Generate A Prompt For Remote Review

If local output is incomplete, generate a prompt:

```bash
lai-dev prompt-template \
  --project "$PWD" \
  --goal "Review the invoice paid-status flow and propose the smallest safe audit logging patch" \
  --file app/Billing/InvoiceService.php \
  --file app/Http/Controllers/PaymentWebhookController.php \
  --file routes/api.php \
  --file tests/Feature/Billing/InvoicePaymentTest.php \
  --file tests/Feature/Billing/PaymentWebhookTest.php \
  --observation "Route POST /payments/webhook calls PaymentWebhookController::store" \
  --observation "PaymentWebhookController::store calls InvoiceService::markPaid" \
  --observation "InvoiceService::markPaid changes status from Pending to Paid" \
  --observation "Existing tests cover successful payment webhook processing"
```

Send the generated prompt and relevant file contents to Codex or Claude.

## Step 11: Final Review

Before committing:

```bash
git status --short
git diff
```

Confirm:

- Only intended files changed.
- Tests pass.
- Audit logging is minimal.
- No unrelated formatting churn was introduced.
- Generated tags or temporary notes are not committed.
