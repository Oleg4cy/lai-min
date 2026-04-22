# Task
Inspect a PHP or Python web application and identify the payment flow.

# Goal
Find where invoice status changes from pending to paid, identify the caller chain, and propose the smallest safe patch for adding audit logging.

# Local Findings
- `rg -n "invoice.*status|status.*invoice|paid|pending" .` found status transitions in `src/Billing/InvoiceService.php`.
- `ctags -R` generated tags for fast Vim navigation.
- `rg -n "InvoiceService|markPaid|PaymentWebhook" .` found webhook entry points.

# Request For Codex Or Claude
Use the listed files and findings. Explain the current flow first. Then propose a minimal patch with tests. Do not rewrite unrelated billing code.
