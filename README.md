# AAV donor QC manuscript code release

This repository preserves the uploaded manuscript-associated AAV donor QC
analysis archive and adds public-release documentation, package integrity
checks, toy smoke-test scaffolding, and optional table-comparison utilities.

This is a packaging-only release. No real-data rerun was performed as part of
this repository assembly, and the release-support utilities do not replace the
archived manuscript analysis workflows.

## Repository organization

This repository contains the manuscript-associated AAV donor QC analysis archive,
together with release-support documentation and validation utilities.

The uploaded `manuscript_analysis.zip` is treated as the authoritative
manuscript analysis archive. The `manuscript_analysis/` directory is the
expanded browsable copy of that archive. The submitted manuscript analyses are
associated with the dated packages preserved under
`manuscript_analysis/packages_archive/`.

Utilities under `tools/validation/` are provided for package integrity checks,
toy smoke tests, and optional comparison against frozen supplementary tables.
They are not intended to replace the manuscript analysis workflows.

The cleaned post-freeze implementation is provided under
`experimental/cleanroom_validation/` for transparency and future development,
but it was not used as the default manuscript-generating workflow.

## Manuscript analysis provenance

The authoritative uploaded manuscript-associated analysis archive is preserved
as `manuscript_analysis.zip`. The expanded archive is available under
`manuscript_analysis/` for browsing. Dated workflow packages under
`manuscript_analysis/packages_archive/` should be treated as the authoritative
archived analysis packages for the submitted manuscript.

This public repository adds documentation, organization, smoke-test scaffolding,
integrity checks, and optional freeze-table comparison utilities. These
additions improve release transparency but do not change the manuscript analysis
archive.

## Quick checks

Verify release file integrity:

```bash
bash workflows/check_package_integrity.sh
```

Run the toy validation smoke test:

```bash
bash workflows/run_smoke_test.sh
```

The toy smoke test checks only release-support utilities on toy files. Passing
it does not prove that manuscript figures or supplementary tables have been
regenerated.

## Important boundaries

- Do not edit `manuscript_analysis.zip`.
- Do not edit the dated packages under `manuscript_analysis/packages_archive/`.
- Do not treat `tools/validation/` as the manuscript-generating workflow.
- Do not treat `experimental/cleanroom_validation/` as replacing the archived
  manuscript analysis packages.
- Use optional compare-freeze utilities only with user-provided candidate and
  reference tables.
