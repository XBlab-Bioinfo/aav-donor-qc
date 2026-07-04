# Student Testing Guide

This guide is for checking repository integrity and toy examples. It is not a
protocol for proving that all manuscript figures have been regenerated.

Passing the toy smoke test does not prove that all manuscript figures have been
regenerated. It only verifies the release-support utilities on toy data.

## Phase 1: Inspect Repository Structure

Confirm that the release contains:

- `manuscript_analysis/`
- `manuscript_analysis.zip`
- `manuscript_analysis/packages_archive/`
- `tools/validation/`
- `experimental/cleanroom_validation/`
- `docs/FROZEN_ANALYSIS_STATEMENT.md`
- `PACKAGE_MANIFEST.tsv`
- `SHA256SUMS.txt`

The uploaded `manuscript_analysis.zip` is the authoritative manuscript analysis
archive. The dated packages under `manuscript_analysis/packages_archive/` are
the authoritative archived manuscript workflow packages.

## Phase 2: Verify SHA256 File Integrity

Run:

```bash
bash workflows/check_package_integrity.sh
```

This checks files listed in `SHA256SUMS.txt`. The checksum file excludes itself.

## Phase 3: Install Validation Utilities

From the repository root:

```bash
python -m pip install -e tools/validation
```

The validation package is for release-support checks only.

## Phase 4: Run Toy Smoke Test

Run:

```bash
bash workflows/run_smoke_test.sh
```

The smoke test uses toy files under `tools/validation/examples/smoke/`. It does
not run real data and does not regenerate manuscript outputs.

## Phase 5: Optionally Run Compare-Freeze

If candidate and reference summary tables are prepared in the future, adapt:

```bash
bash workflows/compare_freeze_template.sh
```

The template uses placeholder paths and is not run automatically.

## Phase 6: Record Discrepancies

Record any missing files, checksum mismatches, validation utility failures, or
table-comparison mismatches. Do not describe toy smoke-test success as
manuscript figure reproduction.
