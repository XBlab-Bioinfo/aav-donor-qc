from aavdonorqc.io import parse_fasta, read_tsv
from aavdonorqc.source_audit import SourceEvent, audit_source_events


def test_source_audit_smoke():
    refs = parse_fasta('examples/smoke/refs/source_panel.fasta')
    events = [SourceEvent.from_row(r) for r in read_tsv('examples/smoke/data/typec_sequences.tsv')]
    calls = audit_source_events(events, refs)
    by_id = {c.event_id: c.source_call for c in calls}
    assert by_id['src_backbone'] == 'backbone-associated'
    assert by_id['src_helper'] == 'pHelper-associated'
    assert by_id['src_unassigned'] == 'unassigned'
