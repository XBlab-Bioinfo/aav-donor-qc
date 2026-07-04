"""General package and manifest QC helpers."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
from pathlib import Path
from typing import Iterable, Mapping


@dataclass(frozen=True)
class ManifestQCRow:
    check: str
    status: str
    value: str
    detail: str


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def validate_manifest(rows: list[dict[str, str]], root: str | Path | None = None) -> list[ManifestQCRow]:
    root_path = Path(root or ".")
    out: list[ManifestQCRow] = []
    if not rows:
        return [ManifestQCRow("manifest_not_empty", "FAIL", "0", "manifest has no rows")]
    required_any = ["sample_id", "sample_type"]
    missing = [c for c in required_any if c not in rows[0]]
    out.append(ManifestQCRow("required_columns", "PASS" if not missing else "FAIL", ",".join(missing) if missing else "OK", "requires sample_id and sample_type"))

    seen = set()
    duplicates = []
    for row in rows:
        sid = row.get("sample_id", "")
        if sid in seen:
            duplicates.append(sid)
        seen.add(sid)
    out.append(ManifestQCRow("duplicate_sample_id", "PASS" if not duplicates else "FAIL", str(len(duplicates)), ",".join(sorted(set(duplicates)))[:200]))

    path_cols = [c for c in ["fastq", "fasta", "blocks", "events", "itr_intervals"] if c in rows[0]]
    missing_files: list[str] = []
    present_files = 0
    for row in rows:
        for col in path_cols:
            val = row.get(col, "")
            if not val:
                continue
            p = Path(val)
            if not p.is_absolute():
                p = root_path / p
            if p.exists():
                present_files += 1
            else:
                missing_files.append(str(p))
    out.append(ManifestQCRow("referenced_files_exist", "PASS" if not missing_files else "FAIL", f"present={present_files}; missing={len(missing_files)}", "; ".join(missing_files[:5])))
    return out


def summarize_duplicate_keys(rows: Iterable[Mapping[str, object]], key_cols: list[str]) -> list[ManifestQCRow]:
    counts: dict[tuple[object, ...], int] = {}
    for row in rows:
        key = tuple(row.get(col, "") for col in key_cols)
        counts[key] = counts.get(key, 0) + 1
    dup = {k: v for k, v in counts.items() if v > 1}
    detail = "; ".join(["|".join(map(str, k)) + f":{v}" for k, v in list(dup.items())[:10]])
    return [ManifestQCRow("duplicate_keys:" + "+".join(key_cols), "PASS" if not dup else "FAIL", str(len(dup)), detail)]
