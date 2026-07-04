"""Configuration defaults matching Supplementary Table S4 where possible."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Any, Mapping


@dataclass(frozen=True)
class AnalysisConfig:
    # General read/alignment filters
    min_read_length: int = 200
    read_quality_filter_min_mean_q: float = 7.0
    read_quality_filter_max_n_fraction: float = 0.05
    min_hsp_len: int = 50
    min_pident: float = 93.0
    gap_merge: int = 20
    min_vector_match_fraction: float = 0.10

    # Donor-body structural classification
    single_full_min_R: float = 0.90
    single_full_min_coverage: float = 0.95
    single_internal_min_R: float = 0.50
    snapback_overlap_min_fraction: float = 0.30
    concatemer_copy_min_median_R: float = 1.30
    concatemer_copy_kcov_min_fraction: float = 0.50
    concatemer_copy_kcov_min_reads: int = 3

    # Clone-level primary structure selection
    minor_complex_min_fraction: float = 0.10
    minor_complex_min_reads: int = 5
    low_support_min_evidence_reads: int = 5
    low_support_min_mapped_reads: int = 8
    low_support_min_pcr_reads: int = 20

    # TypeABC / Type C ITR-gap correction
    coordinate_system: str = "1-based_closed"
    typeabc_decision_order: str = "Type_A -> Type_C -> Type_B"
    typeabc_independent_min_support_reads: int = 5
    typeabc_anchor_min_bp: int = 50
    typea_direct_gap_max_bp: int = 20
    typea_block_query_overlap_max_bp: int = 20
    typeb_itr_bridge_min_bp: int = 30
    typeb_each_side_min_bp: int = 30
    typeb_itr_bridge_min_fraction: float = 0.50
    typec_unassigned_min_bp: int = 50
    typeabc_itr_edge_tolerance_bp: int = 20
    typeabc_breakpoint_tolerance_bp: int = 50

    # ITR terminal analysis
    terminal_topology_buffer_bp: int = 500
    intact_ITR_coverage_threshold: float = 0.90
    truncated_ITR_coverage_threshold: float = 0.15
    sgITR_retained_terminal_ITR_threshold: float = 0.33

    # Source audit
    unmatched_min_bp: int = 50
    source_min_fraction: float = 0.50
    source_min_identity: float = 0.80


DEFAULT_CONFIG = AnalysisConfig()


def load_config(path: str | Path | None = None) -> AnalysisConfig:
    """Load JSON config and overlay it on defaults.

    Parameters
    ----------
    path:
        Optional JSON file. Unknown keys are rejected to catch spelling mistakes.
    """

    if path is None:
        return DEFAULT_CONFIG
    cfg_path = Path(path)
    data = json.loads(cfg_path.read_text())
    if not isinstance(data, Mapping):
        raise ValueError(f"Config must be a JSON object: {cfg_path}")
    allowed = set(asdict(DEFAULT_CONFIG))
    unknown = sorted(set(data) - allowed)
    if unknown:
        raise ValueError(f"Unknown config key(s) in {cfg_path}: {', '.join(unknown)}")
    merged: dict[str, Any] = asdict(DEFAULT_CONFIG)
    merged.update(data)
    return AnalysisConfig(**merged)


def dump_default_config(path: str | Path) -> None:
    Path(path).write_text(json.dumps(asdict(DEFAULT_CONFIG), indent=2, sort_keys=True) + "\n")
