"""Command-line entry points for AAV donor QC modules."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import sys
from typing import Callable

from .config import dump_default_config, load_config
from .compare import compare_tables, summarize_compare
from .converters import convert_blast6_to_blocks, convert_paf_to_blocks
from .io import parse_fasta, read_tsv, require_columns, write_tsv
from .itr import ITRInterval, call_itr_intervals, summarize_itr_by_molecule, summarize_itr_states
from .qc import sha256_file, validate_manifest
from .source_audit import SourceEvent, audit_source_events, summarize_sources
from .structural import AlignmentBlock, classify_blocks, summarize_structural_calls
from .typeabc import TypeABCEvent, classify_typeabc_events, summarize_typeabc



def cmd_blast6_to_blocks(args: argparse.Namespace) -> int:
    convert_blast6_to_blocks(args.blast6, args.out, sample_id=args.sample_id, vector_id=args.vector_id)
    return 0


def cmd_paf_to_blocks(args: argparse.Namespace) -> int:
    convert_paf_to_blocks(args.paf, args.out, sample_id=args.sample_id, vector_id=args.vector_id)
    return 0

def cmd_dump_config(args: argparse.Namespace) -> int:
    dump_default_config(args.out)
    return 0


def cmd_manifest_check(args: argparse.Namespace) -> int:
    rows = read_tsv(args.manifest)
    qc = validate_manifest(rows, root=args.root)
    if args.out:
        write_tsv(args.out, qc)
    else:
        write_tsv(sys.stdout.fileno(), qc)  # type: ignore[arg-type]
    return 0 if all(row.status == "PASS" for row in qc) else 2


def cmd_classify_blocks(args: argparse.Namespace) -> int:
    cfg = load_config(args.config)
    rows = read_tsv(args.blocks)
    require_columns(rows, {"query_id", "donor_length", "q_start", "q_end", "r_start", "r_end"}, "blocks")
    blocks = [AlignmentBlock.from_row(row) for row in rows]
    calls = classify_blocks(blocks, cfg)
    write_tsv(args.out, calls)
    if args.summary:
        write_tsv(args.summary, summarize_structural_calls(calls))
    return 0


def cmd_typeabc(args: argparse.Namespace) -> int:
    cfg = load_config(args.config)
    rows = read_tsv(args.events)
    require_columns(rows, {"event_id", "query_gap_bp", "support_reads", "left_anchor_bp", "right_anchor_bp"}, "typeabc events")
    events = [TypeABCEvent.from_row(row) for row in rows]
    calls = classify_typeabc_events(events, cfg)
    write_tsv(args.out, calls)
    if args.summary:
        write_tsv(args.summary, summarize_typeabc(calls))
    return 0


def cmd_itr_call(args: argparse.Namespace) -> int:
    cfg = load_config(args.config)
    rows = read_tsv(args.intervals)
    require_columns(rows, {"molecule_id", "side", "itr_length"}, "ITR intervals")
    intervals = [ITRInterval.from_row(row) for row in rows]
    calls = call_itr_intervals(intervals, cfg)
    write_tsv(args.out, calls)
    summaries = summarize_itr_by_molecule(
        calls, expected_terminals=args.expected_terminals, zero_fill=not args.no_zero_fill
    )
    if args.molecule_summary:
        write_tsv(args.molecule_summary, summaries)
    if args.summary:
        write_tsv(args.summary, summarize_itr_states(summaries))
    return 0


def cmd_compare_freeze(args: argparse.Namespace) -> int:
    candidate = read_tsv(args.candidate)
    reference = read_tsv(args.reference)
    rows = compare_tables(
        candidate, reference,
        key_cols=args.key_cols, value_cols=args.value_cols,
        abs_tol=args.abs_tol, rel_tol=args.rel_tol,
    )
    write_tsv(args.out, rows)
    summary = summarize_compare(rows)
    if args.summary:
        Path(args.summary).parent.mkdir(parents=True, exist_ok=True)
        Path(args.summary).write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary))
    return 0 if summary["overall"] == "PASS" else 2


def cmd_source_audit(args: argparse.Namespace) -> int:
    cfg = load_config(args.config)
    rows = read_tsv(args.events)
    require_columns(rows, {"event_id", "sequence"}, "source events")
    refs = parse_fasta(args.refs)
    events = [SourceEvent.from_row(row) for row in rows]
    calls = audit_source_events(events, refs, cfg)
    write_tsv(args.out, calls)
    if args.summary:
        write_tsv(args.summary, summarize_sources(calls))
    return 0


def cmd_freeze_qc(args: argparse.Namespace) -> int:
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    files = [Path(x) for x in args.files]
    rows = []
    for file in files:
        rows.append(
            {
                "file": str(file),
                "exists": file.exists(),
                "size_bytes": file.stat().st_size if file.exists() else 0,
                "sha256": sha256_file(file) if file.exists() else "NA",
            }
        )
    write_tsv(outdir / "freeze_file_manifest.tsv", rows)
    report = {
        "n_files": len(files),
        "n_present": sum(1 for row in rows if row["exists"]),
        "n_missing": sum(1 for row in rows if not row["exists"]),
    }
    (outdir / "freeze_qc_summary.json").write_text(json.dumps(report, indent=2) + "\n")
    return 0 if report["n_missing"] == 0 else 2


def cmd_smoke_run(args: argparse.Namespace) -> int:
    repo_root = Path(__file__).resolve().parents[2]
    example_root = repo_root / "examples" / "smoke"
    workdir = Path(args.workdir)
    if workdir.exists() and args.force:
        shutil.rmtree(workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    out = workdir / "out"
    out.mkdir(exist_ok=True)
    cfg = repo_root / "configs" / "defaults.json"

    # Run through Python functions directly for speed and to avoid shell quoting surprises.
    blocks = [AlignmentBlock.from_row(r) for r in read_tsv(example_root / "data" / "alignment_blocks.tsv")]
    structural_calls = classify_blocks(blocks, load_config(cfg))
    write_tsv(out / "structural_calls.tsv", structural_calls)
    write_tsv(out / "structural_summary.tsv", summarize_structural_calls(structural_calls))

    events = [TypeABCEvent.from_row(r) for r in read_tsv(example_root / "data" / "typeabc_events.tsv")]
    typeabc_calls = classify_typeabc_events(events, load_config(cfg))
    write_tsv(out / "typeabc_calls.tsv", typeabc_calls)
    write_tsv(out / "typeabc_summary.tsv", summarize_typeabc(typeabc_calls))

    intervals = [ITRInterval.from_row(r) for r in read_tsv(example_root / "data" / "itr_intervals.tsv")]
    itr_calls = call_itr_intervals(intervals, load_config(cfg))
    itr_summary = summarize_itr_by_molecule(itr_calls)
    write_tsv(out / "itr_calls.tsv", itr_calls)
    write_tsv(out / "itr_molecule_summary.tsv", itr_summary)
    write_tsv(out / "itr_state_summary.tsv", summarize_itr_states(itr_summary))

    refs = parse_fasta(example_root / "refs" / "source_panel.fasta")
    source_events = [SourceEvent.from_row(r) for r in read_tsv(example_root / "data" / "typec_sequences.tsv")]
    source_calls = audit_source_events(source_events, refs, load_config(cfg))
    write_tsv(out / "source_audit.tsv", source_calls)
    write_tsv(out / "source_summary.tsv", summarize_sources(source_calls))

    manifest_rows = read_tsv(example_root / "manifest.tsv")
    write_tsv(out / "manifest_qc.tsv", validate_manifest(manifest_rows, root=example_root))
    (out / "SMOKE_TEST_DONE.txt").write_text("Smoke test completed. Review TSV outputs in this directory.\n")
    print(f"Smoke test completed: {out}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="aavdonor-qc", description="AAV donor input-to-output structural QC helpers")
    sub = parser.add_subparsers(dest="command", required=True)


    p = sub.add_parser("blast6-to-blocks", help="Convert BLAST outfmt 6 hits to alignment-block TSV")
    p.add_argument("--blast6", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--sample-id", default="NA")
    p.add_argument("--vector-id")
    p.set_defaults(func=cmd_blast6_to_blocks)

    p = sub.add_parser("paf-to-blocks", help="Convert minimap2 PAF hits to alignment-block TSV")
    p.add_argument("--paf", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--sample-id", default="NA")
    p.add_argument("--vector-id")
    p.set_defaults(func=cmd_paf_to_blocks)

    p = sub.add_parser("dump-default-config", help="Write default JSON configuration")
    p.add_argument("--out", required=True)
    p.set_defaults(func=cmd_dump_config)

    p = sub.add_parser("manifest-check", help="Validate a sample manifest")
    p.add_argument("--manifest", required=True)
    p.add_argument("--root", default=".")
    p.add_argument("--out", required=True)
    p.set_defaults(func=cmd_manifest_check)

    p = sub.add_parser("classify-blocks", help="Classify donor-body structural calls from an alignment block TSV")
    p.add_argument("--blocks", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--summary")
    p.add_argument("--config")
    p.set_defaults(func=cmd_classify_blocks)

    p = sub.add_parser("typeabc", help="Classify concatemer donor-donor junction events")
    p.add_argument("--events", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--summary")
    p.add_argument("--config")
    p.set_defaults(func=cmd_typeabc)

    p = sub.add_parser("itr-call", help="Call terminal ITR intact/truncated/absent and sgITR retention states")
    p.add_argument("--intervals", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--molecule-summary")
    p.add_argument("--summary")
    p.add_argument("--config")
    p.add_argument("--expected-terminals", type=int, default=2,
                   help="expected terminal ITR intervals per molecule for zero-filling (default 2: L+R)")
    p.add_argument("--no-zero-fill", action="store_true",
                   help="report detected-only means without zero-filling undetected terminals")
    p.set_defaults(func=cmd_itr_call)

    p = sub.add_parser("compare-freeze", help="Compare a candidate summary TSV against a frozen reference TSV")
    p.add_argument("--candidate", required=True)
    p.add_argument("--reference", required=True)
    p.add_argument("--key-cols", nargs="+", required=True)
    p.add_argument("--value-cols", nargs="+", required=True)
    p.add_argument("--abs-tol", type=float, default=0.0)
    p.add_argument("--rel-tol", type=float, default=0.0)
    p.add_argument("--out", required=True)
    p.add_argument("--summary")
    p.set_defaults(func=cmd_compare_freeze)

    p = sub.add_parser("source-audit", help="Audit noncanonical/Type C residual sequences against curated source references")
    p.add_argument("--events", required=True)
    p.add_argument("--refs", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--summary")
    p.add_argument("--config")
    p.set_defaults(func=cmd_source_audit)

    p = sub.add_parser("freeze-qc", help="Create SHA256 manifest for result files")
    p.add_argument("--files", nargs="+", required=True)
    p.add_argument("--outdir", required=True)
    p.set_defaults(func=cmd_freeze_qc)

    p = sub.add_parser("smoke-run", help="Run bundled toy data through all core modules")
    p.add_argument("--workdir", required=True)
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=cmd_smoke_run)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    func: Callable[[argparse.Namespace], int] = args.func
    return func(args)


if __name__ == "__main__":
    raise SystemExit(main())
