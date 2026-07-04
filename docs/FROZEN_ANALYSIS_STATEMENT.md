# Manuscript analysis archive statement

The authoritative analysis code associated with the submitted manuscript is the
uploaded archive `manuscript_analysis.zip`.

The `manuscript_analysis/` directory is the expanded browsable copy of that
archive.

The dated workflow packages under `manuscript_analysis/packages_archive/`
preserve the analysis provenance associated with the manuscript. Files inside
`manuscript_analysis/packages_archive/` should not be modified.

The top-level repository adds documentation, package organization, smoke-test
scaffolding, integrity checks, and optional freeze-table comparison utilities.
These release-support additions do not replace the manuscript analysis archive.

No real-data rerun was performed as part of this packaging-only release.

The cleaned post-freeze implementation under
`experimental/cleanroom_validation/` is provided for transparency and future
development. It is not the default manuscript-generating workflow.
