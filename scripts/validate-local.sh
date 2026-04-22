#!/usr/bin/env bash
set -euo pipefail

PYTHONPATH=src python3 -m compileall -q src
PYTHONPATH=src python3 -m unittest discover -s tests
PYTHONPATH=src python3 -m lai_dev_env.cli --version
PYTHONPATH=src python3 -m lai_dev_env.cli show-config
