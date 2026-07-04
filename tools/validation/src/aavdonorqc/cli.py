"""Command-line entry points for release-support validation utilities."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import sys

from .compare import compare_tables, summarize_compare
from .io import read_tsv, write_tsv
from .qc import sha256_file, validate_manifest


def cmd_compare_freeze(args: argparse.Namespace) -> int:
    candidate = read_tsv(args.candidate)
    reference = read_tsv(args.reference)
    rows = compare_tables(
        candidate,
        reference,
        key_cols=args.key_cols,
        value_cols=args.value_cols,
        abs_tol=args.abs_tol,
        rel_tol=args.rel_tol,
    )
    write_tsv(args.out, rows)
    summary = summarize_compare(rows)
    if args.summary:
        Path(args.summary).parent.mkdir(parents=True, exist_ok=True)
        Path(args.summary).write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, sort_keys=True))
    return 0 if summary["overall"] == "PASS" else 2


def cmd_manifest_check(args: argparse.Namespace) -> int:
    rows = read_tsv(args.manifest)
    qc = validate_manifest(rows, root=args.root)
    write_tsv(args.out, qc)
    return 0 if all(row.status == "PASS" for row in qc) else 2


def cmd_freeze_qc(args: argparse.Namespace) -> int:
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    rows = []
    for file_name in args.files:
        file_path = Path(file_name)
        exists = file_path.exists()
        rows.append(
            {
                "file": str(file_path),
                "exists": exists,
                "size_bytes": file_path.stat().st_size if exists else 0,
                "sha256": sha256_file(file_path) if exists else "NA",
            }
        )
    write_tsv(outdir / "freeze_file_manifest.tsv", rows)
    report = {
        "n_files": len(rows),
        "n_present": sum(1 for row in rows if row["exists"]),
        "n_missing": sum(1 for row in rows if not row["exists"]),
    }
    (outdir / "freeze_qc_summary.json").write_text(json.dumps(report, indent=2) + "\n")
    return 0 if report["n_missing"] == 0 else 2


def cmd_smoke(args: argparse.Namespace) -> int:
    validation_root = Path(__file__).resolve().parents[2]
    example_root = validation_root / "examples" / "smoke"
    workdir = Path(args.workdir)
    if workdir.exists() and args.force:
        shutil.rmtree(workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    out = workdir / "out"
    out.mkdir(parents=True, exist_ok=True)

    manifest_qc = validate_manifest(read_tsv(example_root / "manifest.tsv"), root=example_root)
    write_tsv(out / "manifest_qc.tsv", manifest_qc)

    candidate = [
        {"sample_id": "toy_sample", "metric": "n_records", "n": "3"},
        {"sample_id": "toy_sample", "metric": "n_present_files", "n": "3"},
    ]
    reference = [
        {"sample_id": "toy_sample", "metric": "n_records", "n": "3"},
        {"sample_id": "toy_sample", "metric": "n_present_files", "n": "3"},
    ]
    cmp_rows = compare_tables(candidate, reference, ["sample_id", "metric"], ["n"])
    write_tsv(out / "compare_demo.tsv", cmp_rows)
    summary = summarize_compare(cmp_rows)
    (out / "compare_demo.summary.json").write_text(json.dumps(summary, indent=2) + "\n")

    files = [
        example_root / "manifest.tsv",
        example_root / "data" / "alignment_blocks.tsv",
        example_root / "data" / "typeabc_events.tsv",
    ]
    rows = [
        {
            "file": str(path),
            "exists": path.exists(),
            "size_bytes": path.stat().st_size if path.exists() else 0,
            "sha256": sha256_file(path) if path.exists() else "NA",
        }
        for path in files
    ]
    write_tsv(out / "toy_file_manifest.tsv", rows)
    (out / "SMOKE_TEST_DONE.txt").write_text(
        "Toy release-support smoke test completed. No real data were run.\n"
    )
    print(f"Toy release-support smoke test completed: {out}")
    return 0 if all(row.status == "PASS" for row in manifest_qc) and summary["overall"] == "PASS" else 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="aavdonor-qc-validation",
        description="Release-support validation utilities for the AAV donor QC code release",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("compare-freeze", help="Compare candidate and frozen summary TSV files")
    p.add_argument("--candidate", required=True)
    p.add_argument("--reference", required=True)
    p.add_argument("--key-cols", nargs="+", required=True)
    p.add_argument("--value-cols", nargs="+", required=True)
    p.add_argument("--abs-tol", type=float, default=0.0)
    p.add_argument("--rel-tol", type=float, default=0.0)
    p.add_argument("--out", required=True)
    p.add_argument("--summary")
    p.set_defaults(func=cmd_compare_freeze)

    p = sub.add_parser("manifest-check", help="Validate a sample manifest")
    p.add_argument("--manifest", required=True)
    p.add_argument("--root", default=".")
    p.add_argument("--out", required=True)
    p.set_defaults(func=cmd_manifest_check)

    p = sub.add_parser("freeze-qc", help="Create SHA256 manifest for selected files")
    p.add_argument("--files", nargs="+", required=True)
    p.add_argument("--outdir", required=True)
    p.set_defaults(func=cmd_freeze_qc)

    p = sub.add_parser("smoke", help="Run toy release-support validation checks only")
    p.add_argument("--workdir", default="tools/validation/results/smoke")
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=cmd_smoke)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
