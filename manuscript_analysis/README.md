# AAV TypeABC/Input/Output analysis release candidate (2026-06-24)

This directory is a GitHub upload candidate for the final 2026-06 AAV TypeABC/Input/Output reanalysis code.

## Directory layout

```text
config/             Example YAML files for paths and documented parameters
docs/               Decision tree and IGV/ITR rescue notes
examples/           Placeholder manifests for future small tests
src/                Extracted final code packages
tests/              Smoke-test skeleton and expected-output placeholders
workflows/          Thin wrapper entry points around the frozen scripts
packages_archive/   Original final zip packages retained for provenance
VERSION_MAP.md      Final/deprecated package map
environment.yml     Conda/micromamba environment for reruns
```

## Final code packages included in `src/`

- `src/output_full/`: Output full workflow from FASTQ, independent A2.1, block-topology fix, readcap-capable version.
- `src/output_typeabc_itrgapfix/`: Output TypeC ITR-gap subtraction posthoc/final wrapper.
- `src/input_profile/`: Input profile A2.1/block-topologyfix baseline.
- `src/input_typec_itrgapfix/`: Input TypeC ITR-gap subtraction posthoc.
- `src/freeze_tables/`: Publication freeze table builder.
- `src/extensions/typec_source_audit/`: V4 gap-coordinate-aware TypeC source audit script.

## Final data/result packages not included here

Large results should be stored with the paper source data, not in GitHub:

- `PUBLICATION_FREEZE_V4_TYPEC_ITRGAPFIX_20260623.tar.gz`
- `typeC_source_audit_final_V4_TYPEC_ITRGAPFIX_withInputSeq_20260624.tar.gz`
- `PUBLICATION_ITR_EXTENSION_FINAL_DEDUP_20260620.tar.gz`
- `INPUT_POSITION_PROFILE_FINAL_20260621.tar.gz`
- `INPUT_HSP_INTERVAL_DETAIL_FINAL_20260622.tar.gz`
- `OUTPUT_MAINCLUSTER_COORDINATES_FINAL_20260621.tar.gz`
- `Fig6C_cargo_body_completeness_20260623.tar.gz`

## Usage status

The `workflows/*.sh` files are intentionally thin wrappers around the validated dated packages. This keeps the frozen code unchanged while making the release structure readable.

`workflows/run_typec_source_audit.sh` is the first fully runnable YAML-driven wrapper and has passed a full V4 server smoke test.

Recommended next development step before public GitHub release:

1. Replace thin wrappers with fully parameterized wrappers that parse `config/*.yaml`.
2. Add small example manifests and expected outputs.
3. Add smoke tests for Output panel18, Input batch3 P2452, and freeze-table row counts.
4. Move stable Python modules out of dated package directories into normalized package names.

## Smoke tests

Structural smoke-test skeleton:

```bash
bash tests/run_smoke_tests.sh config/paths.yaml
```

Validated TypeC source-audit smoke test:

```bash
cp config/typec_source_audit.example.yaml config/typec_source_audit.yaml
bash workflows/run_typec_source_audit.sh config/typec_source_audit.yaml
```

PASS logs are stored in `tests/smoke_test_logs/`.

Recommended biological smoke tests:

1. Output A/B/C panel test including TypeC ITRgapfix-sensitive cases.
2. Input batch3 P2452 test after contaminant screen and TypeC ITRgapfix.
3. Freeze table row-count and duplicate-key checks.

## Repository hygiene

Python cache files were removed from this candidate:

- `__pycache__/`
- `*.pyc`
- `*.pyo`

Large data/results are intentionally excluded from GitHub and should remain in the publication source-data release.

## Current final interpretation

Use `PUBLICATION_FREEZE_V4_TYPEC_ITRGAPFIX_20260623.tar.gz` as the final frozen annotation source, and `typeC_source_audit_final_V4_TYPEC_ITRGAPFIX_withInputSeq_20260624.tar.gz` as the final TypeC source-audit extension.

See also:

- `docs/REPRODUCIBILITY.md`
- `docs/DATA_AVAILABILITY.md`
- `docs/YAML_USAGE.md`
- `docs/SCRIPT_LOGIC.md`
- `RELEASE_CHECKLIST_20260624.md`
## First runnable wrapper

`workflows/run_typec_source_audit.sh` has been upgraded from a placeholder to a runnable wrapper using:

```bash
bash workflows/run_typec_source_audit.sh config/typec_source_audit.yaml
```

Create the config from:

```bash
cp config/typec_source_audit.example.yaml config/typec_source_audit.yaml
```

Expected final smoke-test QC for the full V4 dataset:

- Input ordinary-vector TypeC reads: 569
- Output TypeC clones: 1
- Extracted TypeC gap sequences: 574/574
