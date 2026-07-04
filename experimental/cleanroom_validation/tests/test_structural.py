from aavdonorqc.io import read_tsv
from aavdonorqc.structural import AlignmentBlock, classify_blocks


def test_structural_classes_from_smoke_blocks():
    rows = read_tsv('examples/smoke/data/alignment_blocks.tsv')
    calls = classify_blocks([AlignmentBlock.from_row(r) for r in rows])
    by_id = {c.query_id: c.structural_class for c in calls}
    assert by_id['read_full'] == 'Single full'
    assert by_id['read_internal'] == 'Single internal'
    assert by_id['read_concat'] == 'Concatemer-like'
    assert by_id['read_snapback'] == 'Snapback-like'
    assert by_id['read_other'] == 'Other/complex'
    assert by_id['clone_full'] == 'Single full'
    assert by_id['clone_trunc'] == 'Single internal'
    assert by_id['clone_concat'] == 'Concatemer-like'


def test_relative_copy_state_for_concatemer():
    rows = [r for r in read_tsv('examples/smoke/data/alignment_blocks.tsv') if r['query_id'] == 'read_concat']
    call = classify_blocks([AlignmentBlock.from_row(r) for r in rows])[0]
    assert call.relative_copy_state_R == 1.8
    assert call.n_blocks_merged == 2
