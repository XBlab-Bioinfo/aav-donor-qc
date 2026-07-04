"""TypeABC concatemer junction classification and Type C ITR-gap correction."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .config import AnalysisConfig, DEFAULT_CONFIG


@dataclass(frozen=True)
class TypeABCEvent:
    event_id: str
    sample_id: str
    molecule_id: str
    is_concatemer_like: bool
    support_reads: int
    left_anchor_bp: int
    right_anchor_bp: int
    query_gap_bp: int
    itr_explainable_bp: int
    left_itr_bridge_bp: int
    right_itr_bridge_bp: int
    orientation_code: str = "TH"
    same_read_reversal: bool = False
    source_annotation: str = "NA"

    @classmethod
    def from_row(cls, row: dict[str, str]) -> "TypeABCEvent":
        def geti(name: str, default: int = 0) -> int:
            val = row.get(name, "")
            return default if val == "" else int(float(val))

        def getb(name: str, default: bool = False) -> bool:
            val = row.get(name, "")
            if val == "":
                return default
            return str(val).strip().lower() in {"true", "t", "1", "yes", "y"}

        left_itr = geti("left_itr_bridge_bp", geti("itr_bridge_bp", 0))
        right_itr = geti("right_itr_bridge_bp", geti("itr_bridge_bp", 0))
        itr_expl = geti("itr_explainable_bp", max(left_itr, right_itr))
        return cls(
            event_id=row.get("event_id", row.get("molecule_id", row.get("query_id", "NA"))),
            sample_id=row.get("sample_id", "NA"),
            molecule_id=row.get("molecule_id", row.get("query_id", row.get("clone_id", "NA"))),
            is_concatemer_like=getb("is_concatemer_like", True),
            support_reads=geti("support_reads", 1),
            left_anchor_bp=geti("left_anchor_bp", 0),
            right_anchor_bp=geti("right_anchor_bp", 0),
            query_gap_bp=geti("query_gap_bp", 0),
            itr_explainable_bp=itr_expl,
            left_itr_bridge_bp=left_itr,
            right_itr_bridge_bp=right_itr,
            orientation_code=row.get("orientation_code", "TH"),
            same_read_reversal=getb("same_read_reversal", False),
            source_annotation=row.get("source_annotation", "NA"),
        )


@dataclass(frozen=True)
class TypeABCCall:
    event_id: str
    sample_id: str
    molecule_id: str
    typeabc_call: str
    typeabc_classifiable: bool
    residual_extra_nonITR_bp: int
    reason: str
    source_annotation: str


def classify_typeabc_event(event: TypeABCEvent, cfg: AnalysisConfig = DEFAULT_CONFIG) -> TypeABCCall:
    residual = max(0, event.query_gap_bp - event.itr_explainable_bp)

    if not event.is_concatemer_like:
        return TypeABCCall(event.event_id, event.sample_id, event.molecule_id, "NOT_APPLICABLE", False, residual, "not concatemer-like", event.source_annotation)
    if event.support_reads < cfg.typeabc_independent_min_support_reads:
        return TypeABCCall(event.event_id, event.sample_id, event.molecule_id, "UNRESOLVED", False, residual, "insufficient junction support reads", event.source_annotation)
    if min(event.left_anchor_bp, event.right_anchor_bp) < cfg.typeabc_anchor_min_bp:
        return TypeABCCall(event.event_id, event.sample_id, event.molecule_id, "UNRESOLVED", False, residual, "insufficient donor-body anchors", event.source_annotation)
    if event.same_read_reversal or event.orientation_code.upper() in {"HH", "TT"}:
        return TypeABCCall(event.event_id, event.sample_id, event.molecule_id, "UNRESOLVED", False, residual, "snapback/reversal-like topology excluded from TypeABC", event.source_annotation)

    # Final decision order documented in S4: A/B conflict -> Type_A -> Type_C -> Type_B.
    # v0.2.0 fix: the A_B_CONFLICT branch must be evaluated BEFORE Type_A/Type_B,
    # otherwise an event that is simultaneously direct-gap and ITR-bridged is silently
    # collapsed into Type_B. The manuscript reports ambiguous A/B conflicts separately
    # and excludes them from unambiguous Type A/B tests (Figure 6E; STAR Methods).
    has_bridge = (
        event.itr_explainable_bp >= cfg.typeb_itr_bridge_min_bp
        and event.left_itr_bridge_bp >= cfg.typeb_each_side_min_bp
        and event.right_itr_bridge_bp >= cfg.typeb_each_side_min_bp
    )
    direct_gap = event.query_gap_bp <= cfg.typea_direct_gap_max_bp

    if direct_gap and has_bridge:
        return TypeABCCall(event.event_id, event.sample_id, event.molecule_id, "A_B_CONFLICT", False, residual, "direct-gap and ITR-bridge evidence conflict; reported separately and excluded from unambiguous TypeA/TypeB tests", event.source_annotation)
    if direct_gap and not has_bridge:
        return TypeABCCall(event.event_id, event.sample_id, event.molecule_id, "Type_A", True, residual, "direct donor-donor joining without retained ITR bridge", event.source_annotation)
    if residual > cfg.typec_unassigned_min_bp:
        return TypeABCCall(event.event_id, event.sample_id, event.molecule_id, "Type_C", True, residual, "residual non-ITR extra sequence remains >50 bp after ITR-gap correction", event.source_annotation)
    if has_bridge:
        return TypeABCCall(event.event_id, event.sample_id, event.molecule_id, "Type_B", True, residual, "ITR-bridged donor-donor fusion", event.source_annotation)
    return TypeABCCall(event.event_id, event.sample_id, event.molecule_id, "UNRESOLVED", False, residual, "no TypeA/TypeB/TypeC rule satisfied", event.source_annotation)


def classify_typeabc_events(events: Iterable[TypeABCEvent], cfg: AnalysisConfig = DEFAULT_CONFIG) -> list[TypeABCCall]:
    return [classify_typeabc_event(e, cfg) for e in events]


def summarize_typeabc(calls: Iterable[TypeABCCall]) -> list[dict[str, object]]:
    rows = list(calls)
    counts: dict[tuple[str, str], int] = {}
    totals: dict[str, int] = {}
    classifiable_totals: dict[str, int] = {}
    for call in rows:
        counts[(call.sample_id, call.typeabc_call)] = counts.get((call.sample_id, call.typeabc_call), 0) + 1
        totals[call.sample_id] = totals.get(call.sample_id, 0) + 1
        if call.typeabc_classifiable:
            classifiable_totals[call.sample_id] = classifiable_totals.get(call.sample_id, 0) + 1
    output = []
    for (sample_id, call_name), n in sorted(counts.items()):
        denom_all = totals[sample_id]
        denom_classifiable = classifiable_totals.get(sample_id, 0)
        output.append(
            {
                "sample_id": sample_id,
                "typeabc_call": call_name,
                "n": n,
                "denominator_all_concatemer_like": denom_all,
                "fraction_all_concatemer_like": round(n / denom_all, 6) if denom_all else 0,
                "denominator_typeabc_classifiable": denom_classifiable,
                "fraction_typeabc_classifiable": round(n / denom_classifiable, 6) if denom_classifiable and call_name.startswith("Type_") else "NA",
            }
        )
    return output
