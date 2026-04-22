#!/usr/bin/env bash
set -euo pipefail

repo_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repo_dir"

python3 -m pip install --user --editable .
echo "Installed lai-dev in editable mode."
echo "If the command is not found, ensure ~/.local/bin is in PATH."
