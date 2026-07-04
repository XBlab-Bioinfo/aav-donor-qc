# Release Readiness

This repository is organized as a public packaging release around the uploaded
`manuscript_analysis.zip` archive, which is treated as the authoritative
manuscript-associated analysis archive.

## Ready For

- Public inspection of the archived dated manuscript analysis packages.
- Package integrity checking with `SHA256SUMS.txt`.
- Toy smoke testing of release-support utilities.
- Optional future table-level compare-freeze checks with user-provided tables.

## Not Claimed

- No real-data rerun was performed during this packaging-only release.
- This repository assembly does not revalidate manuscript figures.
- The cleaned post-freeze implementation does not replace the archived
  manuscript analysis packages.

## Manual Review Before Public Tag

- Confirm the intended repository name and release tag.
- Confirm external data and reference-access wording in `docs/DATA_AVAILABILITY.md`.
- Confirm whether `LICENSE` applies to the whole repository or only the
  release-support code.
