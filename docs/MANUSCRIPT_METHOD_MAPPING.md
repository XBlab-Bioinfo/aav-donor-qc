# Manuscript Method Mapping

This table is a high-level guide to where manuscript-associated analysis
components are archived. It is intentionally cautious: exact figure-level
reproduction claims require separate verification and are not made by this
packaging-only release.

| Manuscript component | Archived location | Input files expected | Output tables or figures | Notes |
|---|---|---|---|---|
| Output donor-body structural analysis | `manuscript_analysis/packages_archive/typeabc_v2_FINAL_full_from_fastq_independent_A2_1_blocktopologyfix_readcap_20260620.zip` | FASTQ and vector reference inputs described by archived manifests | Output structural calls and summaries | Associated archived package; requires verification before claiming exact figure-level reproduction. |
| Output TypeABC and Type C ITR-gap correction | `manuscript_analysis/packages_archive/typeabc_TypeABC_independent_A2_1_blocktopology_rescue_ITRgapfix_final_20260623.zip` | Final Output A2.1 results and TypeC gap information | TypeABC/TypeC-corrected calls | Associated archived package; dated package is preserved unchanged. |
| Input donor profile workflow | `manuscript_analysis/packages_archive/typeabc_input_profile_20260619_intrablock_independent_A2_1_gapfix_blocktopologyfix.zip` | Input read data and archived manifests | Input profile summaries | Likely corresponding workflow for input profiling; exact table mapping should be verified before figure-level claims. |
| Input Type C ITR-gap posthoc correction | `manuscript_analysis/packages_archive/typeabc_INPUT_TypeC_ITRgap_posthoc_20260623.zip` | Input junction/gap tables from the archived workflow | Input TypeC ITR-gap-corrected annotations | Associated archived package. |
| Publication freeze table building | `manuscript_analysis/packages_archive/publication_freeze_tables_20260620.zip` | Final intermediate annotation tables | Publication freeze-style tables | Associated archived package; final V4 freeze also incorporates later TypeC ITR-gap fields as documented in `VERSION_MAP.md`. |
| Type C source audit | `manuscript_analysis/packages_archive/typeC_source_audit_20260622_V4gapcoordsfix_20260623.zip` | Final V4 freeze and source/reference FASTA inputs | TypeC source-audit tables | Production source attribution should not be confused with toy validation utilities. |
| Optional table-level comparison | `tools/validation/src/aavdonorqc/compare.py` | User-provided candidate and reference summary TSV files | Per-key comparison TSV | Release-support utility only; not a manuscript-generating workflow. |
