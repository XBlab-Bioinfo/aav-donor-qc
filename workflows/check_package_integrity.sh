#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [[ ! -f SHA256SUMS.txt ]]; then
  echo "SHA256SUMS.txt not found" >&2
  exit 2
fi

sha256sum -c SHA256SUMS.txt
