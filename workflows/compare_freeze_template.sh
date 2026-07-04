#!/usr/bin/env bash
set -euo pipefail

# This template is optional and requires user-provided candidate and reference tables.
# It is not run automatically as part of this packaging-only release.

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

export PYTHONPATH="$ROOT/tools/validation/src${PYTHONPATH:+:$PYTHONPATH}"

python -m aavdonorqc.cli compare-freeze \
  --candidate candidate_tables/typeabc_summary.tsv \
  --reference reference_tables/frozen_typeabc_summary.tsv \
  --key-cols sample_id typeabc_call \
  --value-cols n \
  --out qc_outputs/cmp_typeabc.tsv \
  --summary qc_outputs/cmp_typeabc.summary.json
