from aavdonorqc.compare import compare_tables, summarize_compare


def test_compare_tables_passes_identical_counts():
    candidate = [{"sample": "s1", "class": "Type_A", "n": "2"}]
    reference = [{"sample": "s1", "class": "Type_A", "n": "2"}]

    rows = compare_tables(candidate, reference, ["sample", "class"], ["n"])

    assert summarize_compare(rows)["overall"] == "PASS"


def test_compare_tables_detects_mismatch():
    candidate = [{"sample": "s1", "class": "Type_A", "n": "2"}]
    reference = [{"sample": "s1", "class": "Type_A", "n": "3"}]

    rows = compare_tables(candidate, reference, ["sample", "class"], ["n"])

    assert summarize_compare(rows)["overall"] == "FAIL"
