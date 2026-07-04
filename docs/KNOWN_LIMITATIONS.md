# Known Limitations

- The uploaded `manuscript_analysis.zip` is treated as the authoritative
  manuscript analysis archive. The expanded `manuscript_analysis/` directory is
  included for browsing.
- The manuscript-associated analysis archive is preserved as dated workflow
  packages rather than a fully refactored single pipeline.
- The top-level validation tools are release-support utilities and do not
  replace the manuscript analysis archive.
- The cleaned post-freeze implementation under
  `experimental/cleanroom_validation/` may contain algorithmic differences and
  should not be interpreted as the manuscript-generating workflow.
- Source attribution in toy or validation utilities should not be confused with
  the production source-attribution workflow used for manuscript analyses.
- No real-data rerun was performed during this packaging-only release.
