from aavdonorqc.io import read_tsv
from aavdonorqc.typeabc import TypeABCEvent, classify_typeabc_events


def test_typeabc_smoke_calls():
    events = [TypeABCEvent.from_row(r) for r in read_tsv('examples/smoke/data/typeabc_events.tsv')]
    calls = classify_typeabc_events(events)
    by_id = {c.event_id: c for c in calls}
    assert by_id['ev_typeA'].typeabc_call == 'Type_A'
    assert by_id['ev_typeB'].typeabc_call == 'Type_B'
    assert by_id['ev_typeC'].typeabc_call == 'Type_C'
    assert by_id['ev_typeC'].residual_extra_nonITR_bp == 100
    assert by_id['ev_lowSupport'].typeabc_call == 'UNRESOLVED'
    assert by_id['ev_notapp'].typeabc_call == 'NOT_APPLICABLE'
    assert by_id['ev_reversal'].typeabc_call == 'UNRESOLVED'


def test_typec_uses_residual_after_itr_gap_correction():
    event = TypeABCEvent(
        event_id='gapfix', sample_id='s', molecule_id='m', is_concatemer_like=True,
        support_reads=5, left_anchor_bp=100, right_anchor_bp=100,
        query_gap_bp=90, itr_explainable_bp=60, left_itr_bridge_bp=30, right_itr_bridge_bp=30,
    )
    call = classify_typeabc_events([event])[0]
    assert call.residual_extra_nonITR_bp == 30
    assert call.typeabc_call == 'Type_B'
