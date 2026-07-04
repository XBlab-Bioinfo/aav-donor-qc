# aavdonorqc-validation (release-support utilities)

Small, dependency-free validation utilities for the AAV donor QC manuscript code
package. This package is limited to package integrity checks, sample-manifest
checks, a toy smoke test, and optional table-level comparison against frozen
supplementary tables.

This package is **release-support only**. It is not the authoritative
manuscript-generating workflow. The archived manuscript analysis is preserved
under `manuscript_analysis/` (and `manuscript_analysis.zip`) at the repository
root.

## Install

From the repository root:

```bash
python -m pip install -e tools/validation
```

Optional extras: `[test]` (pytest), `[dev]` (pytest + ruff).

## Run the tests

```bash
python -m pip install -e 'tools/validation[test]'
pytest tools/validation
```

The equivalent path-based invocation (no install required) is:

```bash
PYTHONPATH=tools/validation/src pytest tools/validation/tests
```

## Toy smoke test

```bash
bash workflows/run_smoke_test.sh
```

This runs `aavdonorqc.cli smoke` on the toy files under
`tools/validation/examples/smoke/`. It checks only the release-support
utilities; passing it does not prove that manuscript figures or supplementary
tables have been regenerated.

## Command-line interface

```bash
# Validate a sample manifest (required columns, duplicate IDs, referenced files)
aavdonor-qc-validation manifest-check --manifest MANIFEST.tsv --root . --out qc.tsv

# SHA256 manifest for selected files
aavdonor-qc-validation freeze-qc --files a.tsv b.tsv --outdir qc_out/

# Compare a candidate summary table against a frozen reference table
aavdonor-qc-validation compare-freeze \
  --candidate candidate.tsv --reference frozen.tsv \
  --key-cols sample_id metric --value-cols n \
  --out cmp.tsv --summary cmp.summary.json

# Toy release-support smoke test only
aavdonor-qc-validation smoke --workdir results/smoke --force
```

`compare-freeze` and `manifest-check` exit non-zero on any mismatch or failed
check, so they can be used in CI.

See the repository root `README.md` and `docs/` for the full release layout and
the boundaries between release-support utilities and the archived manuscript
analysis.
