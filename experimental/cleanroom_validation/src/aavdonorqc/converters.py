"""Converters from common alignment outputs to the package alignment-block TSV."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

from .io import write_tsv


def blast6_to_blocks_rows(lines: Iterable[str], sample_id: str = "NA", vector_id: str | None = None) -> list[dict[str, object]]:
    """Convert BLAST outfmt 6 to alignment-block rows.

    Expected columns:
    qseqid sseqid pident length qstart qend sstart send qlen slen

    Extra columns are ignored. Coordinates are normalized to 1-based closed.
    """
    rows = []
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) < 10:
            raise ValueError("BLAST6 line requires at least 10 columns: qseqid sseqid pident length qstart qend sstart send qlen slen")
        qseqid, sseqid, pident, length, qstart, qend, sstart, send, qlen, slen = parts[:10]
        strand = "+" if int(float(sstart)) <= int(float(send)) else "-"
        rows.append(
            {
                "sample_id": sample_id,
                "query_id": qseqid,
                "vector_id": vector_id or sseqid,
                "query_length": int(float(qlen)),
                "donor_length": int(float(slen)),
                "q_start": min(int(float(qstart)), int(float(qend))),
                "q_end": max(int(float(qstart)), int(float(qend))),
                "r_start": min(int(float(sstart)), int(float(send))),
                "r_end": max(int(float(sstart)), int(float(send))),
                "strand": strand,
                "aln_len": int(float(length)),
                "pident": float(pident),
            }
        )
    return rows


def paf_to_blocks_rows(lines: Iterable[str], sample_id: str = "NA", vector_id: str | None = None) -> list[dict[str, object]]:
    """Convert minimap2 PAF rows to alignment-block rows.

    PAF uses 0-based half-open query/target coordinates. This converter outputs
    1-based closed coordinates.
    """
    rows = []
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) < 12:
            raise ValueError("PAF line requires at least 12 columns")
        qname, qlen, qstart0, qend0, strand, tname, tlen, tstart0, tend0, nmatch, alen, mapq = parts[:12]
        alen_i = int(alen)
        pident = 100.0 * int(nmatch) / max(1, alen_i)
        rows.append(
            {
                "sample_id": sample_id,
                "query_id": qname,
                "vector_id": vector_id or tname,
                "query_length": int(qlen),
                "donor_length": int(tlen),
                "q_start": int(qstart0) + 1,
                "q_end": int(qend0),
                "r_start": int(tstart0) + 1,
                "r_end": int(tend0),
                "strand": strand,
                "aln_len": alen_i,
                "pident": round(pident, 3),
            }
        )
    return rows


def convert_blast6_to_blocks(infile: str | Path, outfile: str | Path, sample_id: str = "NA", vector_id: str | None = None) -> None:
    with Path(infile).open() as handle:
        rows = blast6_to_blocks_rows(handle, sample_id=sample_id, vector_id=vector_id)
    write_tsv(outfile, rows)


def convert_paf_to_blocks(infile: str | Path, outfile: str | Path, sample_id: str = "NA", vector_id: str | None = None) -> None:
    with Path(infile).open() as handle:
        rows = paf_to_blocks_rows(handle, sample_id=sample_id, vector_id=vector_id)
    write_tsv(outfile, rows)
