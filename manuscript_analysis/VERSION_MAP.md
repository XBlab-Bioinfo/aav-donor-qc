# VERSION_MAP.md

Release candidate: `github_release_candidate_20260624`

Purpose: collect the final reproducible code packages for the 2026-06 TypeABC/Input/Output reanalysis. Historical pilot/debug packages are intentionally excluded.

## Final package map

| Package | Status | Role | Notes |
|---|---|---|---|
| `typeabc_v2_FINAL_full_from_fastq_independent_A2_1_blocktopologyfix_readcap_20260620.zip` | final / core | Output full workflow from FASTQ | Full Output workflow with independent A2.1 and block-topology fix; readcap-capable version. |
| `typeabc_TypeABC_independent_A2_1_blocktopology_rescue_ITRgapfix_final_20260623.zip` | final / core posthoc | Output TypeABC A2.1 + TypeC ITR-gap subtraction | Final Output TypeC ITRgapfix wrapper from A2.1 final results. |
| `typeabc_input_profile_20260619_intrablock_independent_A2_1_gapfix_blocktopologyfix.zip` | final / core | Input profile workflow | Input A2.1/block-topologyfix baseline. Contaminant screen and TypeC posthoc are recorded separately. |
| `typeabc_INPUT_TypeC_ITRgap_posthoc_20260623.zip` | final / core posthoc | Input TypeC ITR-gap subtraction | Final Input TypeC ITRgapfix posthoc using input junction/gap information. |
| `publication_freeze_tables_20260620.zip` | final / freeze builder | Build publication freeze tables | Produces freeze-style annotation/source tables; final V4 freeze uses this family plus TypeC ITRgapfix merged fields. |
| `typeC_source_audit_20260622_V4gapcoordsfix_20260623.zip` | final extension | TypeC source audit | Use with V4 freeze and original input FASTA. Correct final result package is `typeC_source_audit_final_V4_TYPEC_ITRGAPFIX_withInputSeq_20260624.tar.gz`. |

## Final data/result packages outside this code release

| Result package | Status | Purpose |
|---|---|---|
| `PUBLICATION_FREEZE_V4_TYPEC_ITRGAPFIX_20260623.tar.gz` | final main freeze | Final Input/Output annotations after contaminant screen and TypeC ITRgapfix. |
| `typeC_source_audit_final_V4_TYPEC_ITRGAPFIX_withInputSeq_20260624.tar.gz` | final extension result | Final TypeC source audit; Input gap sequences correctly extracted. |
| `PUBLICATION_ITR_EXTENSION_FINAL_DEDUP_20260620.tar.gz` | final extension result | ITR coordinate profiles. |
| `INPUT_POSITION_PROFILE_FINAL_20260621.tar.gz` | final extension result | Input read coordinate/length profile. |
| `INPUT_HSP_INTERVAL_DETAIL_FINAL_20260622.tar.gz` | final extension result | Input HSP interval details. |
| `OUTPUT_MAINCLUSTER_COORDINATES_FINAL_20260621.tar.gz` | final extension result | Output main-cluster coordinate spans. |
| `Fig6C_cargo_body_completeness_20260623.tar.gz` | final extension result | P2043/sgITR cargo-body completeness. |

## Deprecated / do not use as final

| Package/result | Reason |
|---|---|
| `PUBLICATION_FREEZE_V3_CONTAMSCREEN_20260621.tar.gz` | Historical pre-TypeC-ITRgapfix freeze. |
| `OUTPUT_TYPEABC_A2_1_FINAL_SOURCE_20260620.tar.gz` | Historical A2.1 source before TypeC ITRgapfix. |
| `typeC_source_audit_final_TYPEC_ITRGAPFIX_20260623.tar.gz` | Incorrect staging result: Input TypeC gap sequences were not extracted. |
| `typeC_source_audit_final_20260622.tar.gz` | Historical A2.1/V3 TypeC source audit before final V4 TypeC ITRgapfix. |
| `snapbackprotect` variants | Not used in final workflow; over-protected topology transitions. |
| pilot/panel test packages | Development/testing only. |

## Recommended future GitHub organization

Long-term, merge these zip packages into normalized source modules:

```text
src/output_full/
src/input_profile/
src/typeabc/
src/freeze_tables/
src/extensions/typec_source_audit/
workflows/
config/
docs/
tests/
```

For this release candidate, the original final zip packages are retained unchanged in `packages_archive/` for traceability.