#!/usr/bin/env bash
set -euo pipefail

project="${1:-.}"
cd "$project"

echo "Payment-related files:"
fdfind 'Payment|Invoice|Checkout|Billing' .

echo
echo "Status transitions:"
rg -n 'invoice.*status|status.*invoice|markPaid|paid|pending|failed' .

echo
echo "Generating ctags:"
ctags -R --fields=+niazS --extras=+q .
