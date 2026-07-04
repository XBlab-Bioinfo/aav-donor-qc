"""Donor-body structural classification from alignment blocks.

The functions in this module intentionally operate on an alignment-block table
rather than running BLAST/minimap2 themselves. This makes the biological rules
small, testable, and independent of HPC paths. Production workflows can generate
these blocks using BLASTN/minimap2 and then pass the filtered table here.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import groupby
from typing import Iterable

from .config import AnalysisConfig, DEFAULT_CONFIG


@dataclass(frozen=True)
class AlignmentBlock:
    sample_id: str
    query_id: str
    vector_id: str
    query_length: int
    donor_length: int
    q_start: int
    q_end: int
    r_start: int
    r_end: int
    strand: str = "+"
    aln_len: int = 0
    pident: float = 100.0

    @classmethod
    def from_row(cls, row: dict[str, str]) -> "AlignmentBlock":
        def geti(name: str, default: int | None = None) -> int:
            val = row.get(name, "")
            if val == "" and default is not None:
                return default
            return int(float(val))

        q_start = geti("q_start")
        q_end = geti("q_end")
        r_start = geti("r_start")
        r_end = geti("r_end")
        aln_len = geti("aln_len", abs(q_end - q_start) + 1)
        return cls(
            sample_id=row.get("sample_id", "NA"),
            query_id=row["query_id"],
            vector_id=row.get("vector_id", row.get("donor_id", "NA")),
            query_length=geti("query_length", 0),
            donor_length=geti("donor_length"),
            q_start=min(q_start, q_end),
            q_end=max(q_start, q_end),
            r_start=min(r_start, r_end),
            r_end=max(r_start, r_end),
            strand=row.get("strand", "+"),
            aln_len=aln_len,
            pident=float(row.get("pident", 100.0)),
        )

    @property
    def ref_len(self) -> int:
        return max(0, self.r_end - self.r_start + 1)

    @property
    def query_len(self) -> int:
        return max(0, self.q_end - self.q_start + 1)

    @property
    def key(self) -> tuple[str, str, str]:
        return (self.sample_id, self.query_id, self.vector_id)


@dataclass(frozen=True)
class StructuralCall:
    sample_id: str
    query_id: str
    vector_id: str
    donor_length: int
    query_length: int
    n_blocks_raw: int
    n_blocks_merged: int
    donor_coverage_fraction: float
    summed_aligned_bp: int
    relative_copy_state_R: float
    structural_class: str
    snapback_overlap_fraction: float
    reason: str


def filter_blocks(blocks: Iterable[AlignmentBlock], cfg: AnalysisConfig = DEFAULT_CONFIG) -> list[AlignmentBlock]:
    return [b for b in blocks if b.aln_len >= cfg.min_hsp_len and b.pident >= cfg.min_pident]


def _interval_union_length(intervals: Iterable[tuple[int, int]]) -> int:
    cleaned = sorted((min(a, b), max(a, b)) for a, b in intervals if max(a, b) >= min(a, b))
    if not cleaned:
        return 0
    total = 0
    cur_s, cur_e = cleaned[0]
    for s, e in cleaned[1:]:
        if s <= cur_e + 1:
            cur_e = max(cur_e, e)
        else:
            total += cur_e - cur_s + 1
            cur_s, cur_e = s, e
    total += cur_e - cur_s + 1
    return total


def _merge_two(a: AlignmentBlock, b: AlignmentBlock) -> AlignmentBlock:
    return AlignmentBlock(
        sample_id=a.sample_id,
        query_id=a.query_id,
        vector_id=a.vector_id,
        query_length=max(a.query_length, b.query_length),
        donor_length=max(a.donor_length, b.donor_length),
        q_start=min(a.q_start, b.q_start),
        q_end=max(a.q_end, b.q_end),
        r_start=min(a.r_start, b.r_start),
        r_end=max(a.r_end, b.r_end),
        strand=a.strand,
        aln_len=a.aln_len + b.aln_len,
        pident=min(a.pident, b.pident),
    )


def merge_adjacent_blocks(blocks: list[AlignmentBlock], cfg: AnalysisConfig = DEFAULT_CONFIG) -> list[AlignmentBlock]:
    """Merge adjacent same-strand donor-body blocks separated by <= gap_merge in ref coordinates."""

    if not blocks:
        return []
    ordered = sorted(blocks, key=lambda b: (b.query_id, b.vector_id, b.strand, b.q_start, b.r_start))
    merged: list[AlignmentBlock] = []
    current = ordered[0]
    for nxt in ordered[1:]:
        same = current.key == nxt.key and current.strand == nxt.strand
        ref_gap_raw = nxt.r_start - current.r_end - 1
        query_gap_raw = nxt.q_start - current.q_end - 1
        # Only merge truly adjacent blocks on the same pass through the donor body.
        # Repeated copies often reset reference coordinates and must remain separate.
        if same and 0 <= ref_gap_raw <= cfg.gap_merge and 0 <= query_gap_raw <= 2 * cfg.gap_merge:
            current = _merge_two(current, nxt)
        else:
            merged.append(current)
            current = nxt
    merged.append(current)
    return merged


def snapback_overlap_fraction(blocks: list[AlignmentBlock]) -> float:
    best = 0.0
    for i, a in enumerate(blocks):
        for b in blocks[i + 1 :]:
            if a.strand == b.strand:
                continue
            overlap = max(0, min(a.r_end, b.r_end) - max(a.r_start, b.r_start) + 1)
            denom = max(1, min(a.ref_len, b.ref_len))
            best = max(best, overlap / denom)
    return best


def has_concatemer_evidence(blocks: list[AlignmentBlock], donor_length: int, R: float, cfg: AnalysisConfig) -> bool:
    """Require explicit tandem/repeat structural evidence for a Concatemer-like call.

    v0.2.0 fix: in v0.1.0 a high relative copy state R alone (R >= threshold) could
    trigger a Concatemer-like call even without donor-body repeat structure, which can
    over-call concatemers for molecules carrying a duplicated partial segment that is
    not a true donor-donor tandem. We now require explicit repeat evidence
    (same-strand reference-coordinate overlap or a high->low reference reset between
    consecutive query-ordered blocks). R is retained only as a *supporting* condition:
    it can confirm a repeat call but cannot create one on its own.
    """
    if len(blocks) <= 1:
        return False
    q_ordered = sorted(blocks, key=lambda b: b.q_start)
    repeat_structure = False
    for a, b in zip(q_ordered, q_ordered[1:]):
        if a.strand == b.strand:
            ref_overlap = max(0, min(a.r_end, b.r_end) - max(a.r_start, b.r_start) + 1)
            if ref_overlap / max(1, min(a.ref_len, b.ref_len)) >= 0.10:
                repeat_structure = True
                break
            if a.r_end >= donor_length * 0.75 and b.r_start <= donor_length * 0.25:
                repeat_structure = True
                break
    if not repeat_structure:
        return False
    # Repeat structure present. Accept when copy state supports >1 donor unit, or when
    # the repeat signature itself is unambiguous (kept permissive for partial dimers).
    return R >= cfg.concatemer_copy_min_median_R or repeat_structure


def classify_group(raw_blocks: list[AlignmentBlock], cfg: AnalysisConfig = DEFAULT_CONFIG) -> StructuralCall:
    if not raw_blocks:
        raise ValueError("Cannot classify empty block group")
    filtered = filter_blocks(raw_blocks, cfg)
    if not filtered:
        b = raw_blocks[0]
        return StructuralCall(
            sample_id=b.sample_id,
            query_id=b.query_id,
            vector_id=b.vector_id,
            donor_length=b.donor_length,
            query_length=b.query_length,
            n_blocks_raw=len(raw_blocks),
            n_blocks_merged=0,
            donor_coverage_fraction=0.0,
            summed_aligned_bp=0,
            relative_copy_state_R=0.0,
            structural_class="Other/complex",
            snapback_overlap_fraction=0.0,
            reason="no high-confidence donor-body blocks after filters",
        )

    merged = merge_adjacent_blocks(filtered, cfg)
    donor_length = max(b.donor_length for b in filtered)
    query_length = max(b.query_length for b in filtered)
    cov_bp = _interval_union_length((b.r_start, b.r_end) for b in merged)
    coverage = cov_bp / max(1, donor_length)
    summed = sum(b.ref_len for b in merged)
    R = summed / max(1, donor_length)
    sb = snapback_overlap_fraction(merged)

    structural_class: str
    reason: str
    if len(merged) == 1 and coverage >= cfg.single_full_min_coverage and R >= cfg.single_full_min_R:
        structural_class = "Single full"
        reason = "single continuous donor-body block covers >=95% of noITR donor reference at near-unit copy state"
    elif sb >= cfg.snapback_overlap_min_fraction:
        structural_class = "Snapback-like"
        reason = f"opposite-strand donor-body overlap fraction {sb:.3f} >= {cfg.snapback_overlap_min_fraction}"
    elif has_concatemer_evidence(merged, donor_length, R, cfg):
        structural_class = "Concatemer-like"
        reason = "multiple donor-body blocks with repeat/tandem evidence after snapback exclusion"
    elif R >= cfg.single_internal_min_R or len(merged) == 1:
        structural_class = "Single internal"
        reason = "dominant donor-body alignment below full-length threshold without concatemer/snapback evidence"
    else:
        structural_class = "Other/complex"
        reason = "insufficient donor-body coverage or unsupported multi-block topology"

    b0 = filtered[0]
    return StructuralCall(
        sample_id=b0.sample_id,
        query_id=b0.query_id,
        vector_id=b0.vector_id,
        donor_length=donor_length,
        query_length=query_length,
        n_blocks_raw=len(raw_blocks),
        n_blocks_merged=len(merged),
        donor_coverage_fraction=round(coverage, 6),
        summed_aligned_bp=summed,
        relative_copy_state_R=round(R, 6),
        structural_class=structural_class,
        snapback_overlap_fraction=round(sb, 6),
        reason=reason,
    )


def classify_blocks(blocks: Iterable[AlignmentBlock], cfg: AnalysisConfig = DEFAULT_CONFIG) -> list[StructuralCall]:
    ordered = sorted(blocks, key=lambda b: b.key)
    calls: list[StructuralCall] = []
    for _, group in groupby(ordered, key=lambda b: b.key):
        calls.append(classify_group(list(group), cfg))
    return calls


def summarize_structural_calls(calls: Iterable[StructuralCall]) -> list[dict[str, object]]:
    counts: dict[tuple[str, str, str], int] = {}
    totals: dict[tuple[str, str], int] = {}
    for call in calls:
        key = (call.sample_id, call.vector_id, call.structural_class)
        counts[key] = counts.get(key, 0) + 1
        totals[(call.sample_id, call.vector_id)] = totals.get((call.sample_id, call.vector_id), 0) + 1
    rows = []
    for (sample_id, vector_id, structural_class), n in sorted(counts.items()):
        denom = totals[(sample_id, vector_id)]
        rows.append(
            {
                "sample_id": sample_id,
                "vector_id": vector_id,
                "structural_class": structural_class,
                "n": n,
                "denominator": denom,
                "fraction": round(n / denom, 6) if denom else 0,
            }
        )
    return rows
