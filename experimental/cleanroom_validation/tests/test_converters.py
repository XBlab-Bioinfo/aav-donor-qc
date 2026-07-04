from aavdonorqc.converters import blast6_to_blocks_rows, paf_to_blocks_rows


def test_blast6_to_blocks_converter():
    rows = blast6_to_blocks_rows(['read1\tdonor\t99.0\t100\t1\t100\t200\t101\t500\t1000'], sample_id='s')
    row = rows[0]
    assert row['sample_id'] == 's'
    assert row['query_id'] == 'read1'
    assert row['strand'] == '-'
    assert row['r_start'] == 101
    assert row['r_end'] == 200


def test_paf_to_blocks_converter():
    rows = paf_to_blocks_rows(['read1\t500\t0\t100\t+\tdonor\t1000\t100\t200\t95\t100\t60'], sample_id='s')
    row = rows[0]
    assert row['q_start'] == 1
    assert row['q_end'] == 100
    assert row['r_start'] == 101
    assert row['r_end'] == 200
    assert row['pident'] == 95.0
