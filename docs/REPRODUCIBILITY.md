# Reproducibility

This packaging-only release separates archive preservation from optional
release-support checks.

The uploaded `manuscript_analysis.zip` is treated as the authoritative
manuscript analysis archive. The `manuscript_analysis/` directory is included as
an expanded browsable copy.

## 1. Archive integrity

Use `SHA256SUMS.txt` and `workflows/check_package_integrity.sh` to verify that
files have not changed, including `manuscript_analysis.zip` and the dated
packages under `manuscript_analysis/packages_archive/`.

```bash
bash workflows/check_package_integrity.sh
```

The checksum file excludes `SHA256SUMS.txt` itself to avoid self-reference.

## 2. Toy smoke testing

Use `workflows/run_smoke_test.sh` to verify that the release-support utilities
install and run on toy data.

```bash
bash workflows/run_smoke_test.sh
```

The toy smoke test does not run manuscript real-data workflows.

## 3. Optional freeze-table comparison

Use the `tools/validation` compare-freeze utilities to compare candidate summary
tables against manuscript-associated frozen supplementary tables if such
candidate tables are generated in the future.

See `workflows/compare_freeze_template.sh` for placeholder command structure.

This packaging-only release does not rerun real data and does not itself
revalidate manuscript figures.
