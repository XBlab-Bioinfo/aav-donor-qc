from aavdonorqc.io import read_tsv
from aavdonorqc.itr import ITRInterval, call_itr_intervals, summarize_itr_by_molecule


def test_itr_interval_states_and_sgitr_summary():
    intervals = [ITRInterval.from_row(r) for r in read_tsv('examples/smoke/data/itr_intervals.tsv')]
    calls = call_itr_intervals(intervals)
    by_key = {(c.molecule_id, c.side): c for c in calls}
    assert by_key[('clone_dual', 'L')].terminal_state == 'intact'
    assert by_key[('clone_single', 'L')].terminal_state == 'truncated'
    assert by_key[('clone_no', 'L')].terminal_state == 'absent'
    summaries = {s.molecule_id: s.itr_state for s in summarize_itr_by_molecule(calls)}
    assert summaries['clone_dual'] == 'Dual-ITR'
    assert summaries['clone_single'] == 'Single-ITR'
    assert summaries['clone_no'] == 'No-ITR'
