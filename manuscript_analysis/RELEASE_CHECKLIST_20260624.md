# Release checklist

- [x] Final code packages copied to `packages_archive/`.
- [x] Final packages extracted under `src/`.
- [x] Historical/pilot/debug packages excluded.
- [x] `VERSION_MAP.md` records final and deprecated versions.
- [x] Example YAML configs added.
- [x] TypeC source-audit wrapper is runnable from YAML.
- [x] Server smoke test passed for V4 TypeC source audit.
- [x] Smoke-test PASS logs copied to `tests/smoke_test_logs/`.
- [x] Large data/result files excluded from GitHub package.
- [x] `.gitignore` added.
- [x] `environment.yml` added.

Before public GitHub release:

- [ ] Optionally add a tiny synthetic/minimal example dataset.
- [ ] Optionally normalize dated package directories into importable Python modules.
- [ ] Optionally add CI that runs structural checks without large source data.
