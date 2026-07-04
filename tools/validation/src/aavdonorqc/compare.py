"""Compare a candidate summary table against a frozen reference table.

This module provides the reproducibility check that v0.1.0 promised but did not
ship: the README told students that "final real-data counts must match the
Supplementary Data freeze counts exactly," yet there was no command to actually
perform that comparison (``freeze-qc`` only computed SHA256 file digests).

``compare_tables`` joins a candidate table and a reference table on one or more
key columns, compares one or more value columns (with optional absolute/relative
tolerance for numeric values), and returns a per-key diff plus an overall PASS/FAIL.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence


@dataclass(frozen=True)
class CompareRow:
    key: str
    column: str
    candidate: str
    reference: str
    status: str
    abs_diff: str
    detail: str


def _to_float(value: str):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def compare_tables(
    candidate: Sequence[Mapping[str, str]],
    reference: Sequence[Mapping[str, str]],
    key_cols: Sequence[str],
    value_cols: Sequence[str],
    abs_tol: float = 0.0,
    rel_tol: float = 0.0,
) -> list[CompareRow]:
    """Return a per-(key, value-column) comparison of candidate vs reference.

    Numeric values are compared with the supplied tolerances; non-numeric values are
    compared as exact strings. Keys present in only one table are reported as
    MISSING_IN_CANDIDATE or MISSING_IN_REFERENCE.
    """

    def index(rows: Sequence[Mapping[str, str]]) -> dict[str, Mapping[str, str]]:
        out: dict[str, Mapping[str, str]] = {}
        for row in rows:
            key = "|".join(str(row.get(col, "")) for col in key_cols)
            out[key] = row
        return out

    cand_idx = index(candidate)
    ref_idx = index(reference)
    all_keys = sorted(set(cand_idx) | set(ref_idx))

    results: list[CompareRow] = []
    for key in all_keys:
        if key not in cand_idx:
            results.append(CompareRow(key, "*", "NA", "present", "MISSING_IN_CANDIDATE", "NA", "key absent from candidate"))
            continue
        if key not in ref_idx:
            results.append(CompareRow(key, "*", "present", "NA", "MISSING_IN_REFERENCE", "NA", "key absent from reference"))
            continue
        for col in value_cols:
            cval = str(cand_idx[key].get(col, ""))
            rval = str(ref_idx[key].get(col, ""))
            cf, rf = _to_float(cval), _to_float(rval)
            if cf is not None and rf is not None:
                diff = abs(cf - rf)
                allowed = max(abs_tol, rel_tol * abs(rf))
                status = "MATCH" if diff <= allowed else "MISMATCH"
                results.append(CompareRow(key, col, cval, rval, status, f"{diff:.6g}", f"allowed={allowed:.6g}"))
            else:
                status = "MATCH" if cval == rval else "MISMATCH"
                results.append(CompareRow(key, col, cval, rval, status, "NA", "string comparison"))
    return results


def summarize_compare(rows: Sequence[CompareRow]) -> dict[str, object]:
    n = len(rows)
    n_match = sum(1 for r in rows if r.status == "MATCH")
    n_mismatch = sum(1 for r in rows if r.status == "MISMATCH")
    n_missing = sum(1 for r in rows if r.status.startswith("MISSING"))
    return {
        "n_comparisons": n,
        "n_match": n_match,
        "n_mismatch": n_mismatch,
        "n_missing": n_missing,
        "overall": "PASS" if (n_mismatch == 0 and n_missing == 0 and n > 0) else "FAIL",
    }
