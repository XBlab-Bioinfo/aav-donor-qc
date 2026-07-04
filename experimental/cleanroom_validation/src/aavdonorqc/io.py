"""Small TSV/FASTA helpers used by command-line tools."""

from __future__ import annotations

import csv
from dataclasses import asdict, is_dataclass
from pathlib import Path
from typing import Iterable, Iterator, Mapping, Sequence


def read_tsv(path: str | Path) -> list[dict[str, str]]:
    with Path(path).open(newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def write_tsv(path: str | Path, rows: Iterable[Mapping[str, object] | object], fieldnames: Sequence[str] | None = None) -> None:
    rows_list: list[dict[str, object]] = []
    for row in rows:
        if is_dataclass(row):
            rows_list.append(asdict(row))
        elif isinstance(row, Mapping):
            rows_list.append(dict(row))
        else:
            raise TypeError(f"Cannot write row of type {type(row)}")
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if fieldnames is None:
        keys: list[str] = []
        seen = set()
        for row in rows_list:
            for key in row:
                if key not in seen:
                    seen.add(key)
                    keys.append(key)
        fieldnames = keys
    with out_path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(fieldnames), delimiter="\t", extrasaction="ignore")
        writer.writeheader()
        for row in rows_list:
            writer.writerow(row)


def parse_fasta(path: str | Path) -> dict[str, str]:
    records: dict[str, list[str]] = {}
    current: str | None = None
    with Path(path).open() as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            if line.startswith(">"):
                current = line[1:].split()[0]
                if current in records:
                    raise ValueError(f"Duplicate FASTA record name: {current}")
                records[current] = []
            else:
                if current is None:
                    raise ValueError(f"FASTA sequence before header in {path}")
                records[current].append(line.upper())
    return {name: "".join(seq) for name, seq in records.items()}


def write_fasta(path: str | Path, records: Mapping[str, str], width: int = 80) -> None:
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w") as handle:
        for name, seq in records.items():
            handle.write(f">{name}\n")
            seq = seq.upper()
            for i in range(0, len(seq), width):
                handle.write(seq[i : i + width] + "\n")


def parse_fastq_lengths(path: str | Path) -> Iterator[tuple[str, int, float, float]]:
    """Yield read id, length, mean Q, and N fraction from a FASTQ file.

    Mean Q assumes Sanger/ONT Phred+33 quality strings.
    """

    with Path(path).open() as handle:
        while True:
            header = handle.readline().rstrip()
            if not header:
                return
            seq = handle.readline().rstrip().upper()
            plus = handle.readline().rstrip()
            qual = handle.readline().rstrip()
            if not header.startswith("@") or not plus.startswith("+"):
                raise ValueError(f"Malformed FASTQ around header {header!r}")
            read_id = header[1:].split()[0]
            mean_q = sum(max(0, ord(ch) - 33) for ch in qual) / max(1, len(qual))
            n_frac = seq.count("N") / max(1, len(seq))
            yield read_id, len(seq), mean_q, n_frac


def reverse_complement(seq: str) -> str:
    table = str.maketrans("ACGTRYKMSWBDHVNacgtrykmswbdhvn", "TGCAYRMKSWVHDBNtgcayrmkswvhdbn")
    return seq.translate(table)[::-1]


def require_columns(rows: Sequence[Mapping[str, str]], required: set[str], table_name: str) -> None:
    if not rows:
        raise ValueError(f"{table_name} is empty")
    missing = sorted(required - set(rows[0]))
    if missing:
        raise ValueError(f"{table_name} missing required column(s): {', '.join(missing)}")
