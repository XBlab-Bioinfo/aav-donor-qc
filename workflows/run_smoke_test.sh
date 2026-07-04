#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

export PYTHONPATH="$ROOT/tools/validation/src${PYTHONPATH:+:$PYTHONPATH}"
python -m aavdonorqc.cli smoke \
  --workdir "$ROOT/tools/validation/results/smoke" \
  --force
