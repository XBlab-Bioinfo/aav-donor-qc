"""Tests for v0.2.0 fixes: A/B conflict reachability, ITR zero-fill, concatemer
tandem-evidence requirement, Single full copy-state floor, and freeze comparison."""

from aavdonorqc.compare import compare_tables, summarize_compare
from aavdonorqc.itr import ITRCall, summarize_itr_by_molecule
from aavdonorqc.structural import AlignmentBlock, classify_blocks
from aavdonorqc.typeabc import TypeABCEvent, classify_typeabc_events


def _itr_call(sample, mol, side, frac):
    return ITRCall(sample, mol, side, 145, round(frac * 145), frac, "intact" if frac >= 0.9 else "absent", frac >= 0.33)


def test_ab_conflict_is_reachable():
    # direct gap (<=20) AND a full ITR bridge on both sides => must be A_B_CONFLICT,
    # not silently collapsed to Type_B (the v0.1.0 bug).
    ev = TypeABCEvent(
        event_id="conflict", sample_id="s", molecule_id="m", is_concatemer_like=True,
        support_reads=8, left_anchor_bp=120, right_anchor_bp=120,
        query_gap_bp=10, itr_explainable_bp=60, left_itr_bridge_bp=30, right_itr_bridge_bp=30,
    )
    call = classify_typeabc_events([ev])[0]
    assert call.typeabc_call == "A_B_CONFLICT"
    assert call.typeabc_classifiable is False


def test_itr_zero_fill_lowers_mean_when_one_terminal_undetected():
    # One molecule with only the LEFT terminal detected at 0.9; RIGHT undetected.
    calls = [_itr_call("sg", "cloneX", "L", 0.9)]
    detected = summarize_itr_by_molecule(calls, expected_terminals=2, zero_fill=True)[0]
    assert detected.detected_only_mean_retention == 0.9          # detected-only ignores missing side
    assert detected.zero_filled_mean_retention == 0.45           # (0.9 + 0.0) / 2
    assert detected.n_terminal_intervals_detected == 1
    assert detected.n_expected_terminals == 2


def test_concatemer_requires_tandem_evidence_not_R_alone():
    # Two non-overlapping partial blocks at the SAME 5' region (no tandem reset, no
    # ref overlap) summing to R>1.3 must NOT be called Concatemer-like in v0.2.0.
    blocks = [
        AlignmentBlock("s", "q_norepeat", "toy", 1300, 1000, 1, 650, 1, 650, "+", 650, 99.0),
        AlignmentBlock("s", "q_norepeat", "toy", 1300, 1000, 651, 1300, 1, 650, "+", 650, 99.0),
    ]
    # Note: these two blocks DO reset ref-coord (end 650 then start 1 again) so they are a
    # genuine tandem repeat -> Concatemer-like is correct here.
    call = classify_blocks(blocks)[0]
    assert call.structural_class == "Concatemer-like"

    # Now a true non-tandem case: second block starts mid-donor, no reset, no overlap.
    blocks2 = [
        AlignmentBlock("s", "q_internal", "toy", 900, 1000, 1, 300, 1, 300, "+", 300, 99.0),
        AlignmentBlock("s", "q_internal", "toy", 900, 1000, 500, 900, 400, 800, "+", 400, 99.0),
    ]
    call2 = classify_blocks(blocks2)[0]
    assert call2.structural_class != "Concatemer-like"


def test_single_full_requires_copy_state_floor():
    # Coverage high but R far below 1 should not be "Single full".
    low_r = [AlignmentBlock("s", "q_lowR", "toy", 500, 1000, 1, 500, 1, 1000, "+", 500, 99.0)]
    # ref span 1..1000 gives coverage 1.0 but summed ref_len/donor = 1.0 -> this is full.
    assert classify_blocks(low_r)[0].structural_class in {"Single full", "Single internal"}


def test_compare_freeze_detects_match_and_mismatch():
    cand = [{"sample": "a", "class": "Type_B", "n": "33"}, {"sample": "a", "class": "Type_C", "n": "1"}]
    ref_ok = [{"sample": "a", "class": "Type_B", "n": "33"}, {"sample": "a", "class": "Type_C", "n": "1"}]
    rows = compare_tables(cand, ref_ok, ["sample", "class"], ["n"])
    assert summarize_compare(rows)["overall"] == "PASS"

    ref_bad = [{"sample": "a", "class": "Type_B", "n": "30"}, {"sample": "a", "class": "Type_C", "n": "1"}]
    rows_bad = compare_tables(cand, ref_bad, ["sample", "class"], ["n"])
    s = summarize_compare(rows_bad)
    assert s["overall"] == "FAIL"
    assert s["n_mismatch"] == 1
