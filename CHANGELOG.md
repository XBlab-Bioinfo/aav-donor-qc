# Changelog

## Packaging release candidate — 2026-07-03 pre-release review fixes

Small packaging fixes from a pre-release review. No manuscript analysis code,
no archived package, and no analysis parameter was changed.

- Added `tools/validation/README.md`. `tools/validation/pyproject.toml` declared
  `readme = "README.md"`, so `pip install -e tools/validation` (used by the
  student testing guide and smoke workflow) previously failed on the missing
  file. Editable install and the console entry point now work.
- Restored the toy test fixtures and default config for the
  `experimental/cleanroom_validation/` package: `examples/smoke/` (a byte-for-byte
  copy of `tools/validation/examples/smoke/`), `configs/defaults.json`
  (serialized from the package's own `DEFAULT_CONFIG`, no values changed), and a
  minimal `pyproject.toml`. Its shipped test suite previously failed 7 of 16
  tests and its `smoke-run` command crashed because these files were absent from
  this directory. All 16 tests and `smoke-run` now pass.
- Normalized `SHA256SUMS.txt` and `PACKAGE_MANIFEST.tsv` from CRLF (and a UTF-8
  BOM in the manifest) to plain LF for portable `sha256sum -c` verification, and
  regenerated both to cover the added files. `PACKAGE_MANIFEST.tsv` rows are now
  sorted by path.

## Packaging release candidate

- Preserved the manuscript-associated analysis archive under `manuscript_analysis/`.
- Preserved dated manuscript workflow packages under
  `manuscript_analysis/packages_archive/` unchanged.
- Added public-release documentation clarifying that this is a packaging-only
  assembly and that no real-data rerun was performed.
- Added release-support validation utilities under `tools/validation/`.
- Added optional table-level `compare-freeze` utility for future candidate vs.
  frozen summary-table comparisons.
- Added toy smoke-test workflow for validation utilities only.
- Placed the cleaned post-freeze implementation under
  `experimental/cleanroom_validation/` for transparency and future development.

This changelog describes repository packaging. It does not claim that the
release-support utilities generated or revalidated manuscript figures.
