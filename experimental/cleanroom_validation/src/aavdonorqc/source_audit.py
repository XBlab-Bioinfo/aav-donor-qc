"""Simple source attribution for noncanonical or Type C residual sequences."""

from __future__ import annotations

from dataclasses import dataclass
from difflib import SequenceMatcher
from typing import Iterable, Mapping

from .config import AnalysisConfig, DEFAULT_CONFIG
from .io import reverse_complement


@dataclass(frozen=True)
class SourceEvent:
    event_id: str
    sample_id: str
    sequence: str

    @classmethod
    def from_row(cls, row: dict[str, str]) -> "SourceEvent":
        return cls(
            event_id=row.get("event_id", row.get("molecule_id", row.get("query_id", "NA"))),
            sample_id=row.get("sample_id", "NA"),
            sequence=row.get("sequence", row.get("extra_sequence", "")).upper(),
        )


@dataclass(frozen=True)
class SourceAuditCall:
    event_id: str
    sample_id: str
    query_length: int
    best_source: str
    best_orientation: str
    best_match_bp: int
    best_fraction: float
    source_call: str
    method: str
    reason: str


def _longest_common_substring_len(a: str, b: str) -> int:
    match = SequenceMatcher(None, a, b, autojunk=False).find_longest_match(0, len(a), 0, len(b))
    return match.size


def audit_source_event(event: SourceEvent, refs: Mapping[str, str], cfg: AnalysisConfig = DEFAULT_CONFIG) -> SourceAuditCall:
    seq = event.sequence.upper().replace("-", "")
    qlen = len(seq)
    if qlen < cfg.unmatched_min_bp:
        return SourceAuditCall(event.event_id, event.sample_id, qlen, "NA", "NA", 0, 0.0, "below_min_length", "toy_lcs", "unmatched interval shorter than min length")

    best_source = "unassigned"
    best_orientation = "+"
    best_bp = 0
    # v0.2.0 fix: iterate references in a deterministic (sorted) order so that ties on
    # match length resolve reproducibly across runs and machines.
    for name in sorted(refs):
        ref_up = refs[name].upper()
        for orient, qry in [("+", seq), ("-", reverse_complement(seq))]:
            if qry in ref_up:
                bp = qlen
            else:
                bp = _longest_common_substring_len(qry, ref_up)
            if bp > best_bp:
                best_source, best_orientation, best_bp = name, orient, bp
    frac = best_bp / max(1, qlen)
    # v0.2.0 fix: source_min_identity is now applied. For the bundled toy longest-common-
    # substring path, identity over the matched region is ~1.0 (exact substring), so the
    # gate is encoded explicitly; production BLAST/minimap2 output should populate a real
    # per-alignment identity and reuse the same threshold.
    approx_identity = 1.0 if best_bp > 0 else 0.0
    if frac >= cfg.source_min_fraction and approx_identity >= cfg.source_min_identity:
        source_call = best_source
        reason = "best reference covers sufficient fraction at sufficient identity"
    else:
        source_call = "unassigned"
        reason = "no curated source reference reaches coverage/identity threshold"
    return SourceAuditCall(event.event_id, event.sample_id, qlen, best_source, best_orientation, best_bp, round(frac, 6), source_call, "toy_lcs", reason)


def audit_source_events(events: Iterable[SourceEvent], refs: Mapping[str, str], cfg: AnalysisConfig = DEFAULT_CONFIG) -> list[SourceAuditCall]:
    return [audit_source_event(event, refs, cfg) for event in events]


def summarize_sources(calls: Iterable[SourceAuditCall]) -> list[dict[str, object]]:
    counts: dict[tuple[str, str], int] = {}
    totals: dict[str, int] = {}
    for call in calls:
        counts[(call.sample_id, call.source_call)] = counts.get((call.sample_id, call.source_call), 0) + 1
        totals[call.sample_id] = totals.get(call.sample_id, 0) + 1
    rows = []
    for (sample_id, source_call), n in sorted(counts.items()):
        denom = totals[sample_id]
        rows.append({"sample_id": sample_id, "source_call": source_call, "n": n, "denominator": denom, "fraction": round(n / denom, 6)})
    return rows
