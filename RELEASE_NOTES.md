# Release Notes

This repository is a polished public packaging candidate for the
manuscript-associated AAV donor QC code archive.

## Included

- The frozen manuscript-associated analysis archive under `manuscript_analysis/`.
- Dated manuscript workflow packages under `manuscript_analysis/packages_archive/`.
- Release-support documentation under `docs/`.
- Validation utilities under `tools/validation/` for manifest checks, toy smoke
  tests, SHA256 checks, and optional table-level compare-freeze checks.
- A cleaned post-freeze implementation under `experimental/cleanroom_validation/`
  for transparency and future development.

## Not Claimed

- No real-data rerun was performed as part of this packaging-only release.
- The validation utilities do not replace the manuscript analysis archive.
- The cleaned post-freeze implementation did not generate the submitted
  manuscript figures or supplementary tables.
