from pathlib import Path

from aavdonorqc.qc import sha256_file, validate_manifest


def test_sha256_file(tmp_path: Path):
    target = tmp_path / "toy.txt"
    target.write_text("abc\n")

    assert sha256_file(target) == "edeaaff3f1774ad2888673770c6d64097e391bc362d7d6fb34982ddf0efd18cb"


def test_validate_manifest_passes_existing_files(tmp_path: Path):
    data = tmp_path / "data.tsv"
    data.write_text("x\n")
    rows = [{"sample_id": "s1", "sample_type": "toy", "blocks": "data.tsv"}]

    qc = validate_manifest(rows, root=tmp_path)

    assert all(row.status == "PASS" for row in qc)
