# AAV Donor QC code package v0.1.0

This repository is a reviewer/student-testable code package for the AAV donor
input-to-output structural QC manuscript. It turns the main biological decision
rules into small, auditable Python modules with command-line wrappers, toy smoke
files, and pytest tests.

## What this package is

- A clean release-candidate scaffold for graduate students to test, profile, and
  optimize before final journal submission.
- A path-independent implementation of core table-level rules: donor-body
  structural classification, terminal ITR state calling, TypeABC junction calling,
  Type C ITR-gap correction, noncanonical source audit, and result-file SHA256 QC.
- A smoke-testable package that should run on a laptop without raw sequencing data.

## What this package is not yet

- It does not include full raw POD5/FASTQ datasets or large intermediate archives.
- It does not redistribute external references such as hg38.
- It does not replace the original validated HPC packages until the students run
  real-data cross-validation against the final Supplementary Data outputs.
- It operates on alignment-block/event tables for reproducibility and unit testing;
  production workflows should generate those tables with BLASTN/minimap2/cutadapt
  according to the manuscript methods and Supplementary Table S4.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -U pip
python -m pip install -e '.[test]'
pytest
bash workflows/run_smoke_test.sh
```

Expected smoke outputs are written to `results/smoke/`.

## Core CLI commands

```bash
# Optional: convert validated BLAST/minimap2 output to alignment-block TSV
aavdonor-qc blast6-to-blocks --blast6 hits.blast6.tsv --sample-id sample1 --out results/sample1.blocks.tsv
aavdonor-qc paf-to-blocks --paf hits.paf --sample-id sample1 --out results/sample1.blocks.tsv

# 1) Validate manifest paths and duplicate sample IDs
aavdonor-qc manifest-check \
  --manifest examples/smoke/manifest.tsv \
  --root examples/smoke \
  --out results/smoke/manifest_qc.tsv

# 2) Donor-body structural classification from alignment blocks
aavdonor-qc classify-blocks \
  --blocks examples/smoke/data/alignment_blocks.tsv \
  --config configs/defaults.json \
  --out results/smoke/structural_calls.tsv \
  --summary results/smoke/structural_summary.tsv

# 3) TypeABC concatemer junction classification
aavdonor-qc typeabc \
  --events examples/smoke/data/typeabc_events.tsv \
  --config configs/defaults.json \
  --out results/smoke/typeabc_calls.tsv \
  --summary results/smoke/typeabc_summary.tsv

# 4) Terminal ITR retention and sgITR state calls
aavdonor-qc itr-call \
  --intervals examples/smoke/data/itr_intervals.tsv \
  --config configs/defaults.json \
  --out results/smoke/itr_calls.tsv \
  --molecule-summary results/smoke/itr_molecule_summary.tsv \
  --summary results/smoke/itr_state_summary.tsv

# 5) Type C / noncanonical source audit against curated references
aavdonor-qc source-audit \
  --events examples/smoke/data/typec_sequences.tsv \
  --refs examples/smoke/refs/source_panel.fasta \
  --config configs/defaults.json \
  --out results/smoke/source_audit.tsv \
  --summary results/smoke/source_summary.tsv
```

```bash
# 6) NEW in v0.2.0: numerically compare an output summary against a frozen reference
#    (e.g. counts exported from Supplementary Data 5/6). Exits non-zero on any mismatch.
aavdonor-qc compare-freeze \
  --candidate results/smoke/structural_summary.tsv \
  --reference freeze/SuppData5_structural_counts.tsv \
  --key-cols sample_id structural_class --value-cols n \
  --out results/smoke/cmp_structural.tsv
```

> v0.2.0 also makes `itr-call` report both `detected_only_mean_retention` and
> `zero_filled_mean_retention` (use `--expected-terminals` / `--no-zero-fill`), so the
> sgITR terminal-ITR statistic in Figure S6C can be reproduced. See `CHANGELOG.md`.

## Repository map

| Path | Purpose |
|---|---|
| `src/aavdonorqc/` | Core Python modules and CLI |
| `configs/defaults.json` | S4-aligned parameter defaults |
| `configs/typec_source_audit.example.yaml` | YAML-style wrapper example for source audit |
| `examples/smoke/` | Tiny toy data and references for smoke testing |
| `tests/` | Unit tests for structural, TypeABC, ITR, source audit, and CLI smoke paths |
| `workflows/` | Shell wrappers for students and reviewers |
| `docs/STUDENT_TESTING_CHECKLIST.md` | Test plan before final submission |
| `review/CODE_PACKAGE_AUDIT.md` | Audit of the uploaded package and release-readiness gap list |

## Student cross-validation target before submission

The package can be uploaded as a GitHub release candidate only after students
confirm all of the following on the real data freeze:

1. All unit tests and smoke tests pass on a clean environment.
2. CLI outputs are path independent and contain no server-specific absolute paths.
3. Final real-data counts match the Supplementary Data freeze counts exactly, or
   all differences have a documented reason and approved patch.
4. At least 5-10% of calls in each structural class are manually checked against
   IGV or representative long-read plots.
5. External references are documented but not redistributed unless licensing allows it.
6. A release tag, SHA256 manifest, and private reviewer link are created.

