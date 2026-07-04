"""Terminal ITR retention and state calls."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import groupby
from statistics import mean
from typing import Iterable

from .config import AnalysisConfig, DEFAULT_CONFIG


@dataclass(frozen=True)
class ITRInterval:
    sample_id: str
    molecule_id: str
    side: str
    itr_length: int
    covered_bases: int

    @classmethod
    def from_row(cls, row: dict[str, str]) -> "ITRInterval":
        covered = row.get("covered_bases", row.get("covered_bp", ""))
        if covered == "" and row.get("coverage_fraction") not in (None, ""):
            itr_len = int(float(row.get("itr_length", row.get("interval_length", "145"))))
            covered = str(round(float(row["coverage_fraction"]) * itr_len))
        return cls(
            sample_id=row.get("sample_id", "NA"),
            molecule_id=row.get("molecule_id", row.get("query_id", row.get("clone_id", "NA"))),
            side=row.get("side", row.get("terminal_side", "NA")),
            itr_length=int(float(row.get("itr_length", row.get("interval_length", "145")))),
            covered_bases=int(float(covered or 0)),
        )

    @property
    def coverage_fraction(self) -> float:
        return self.covered_bases / max(1, self.itr_length)


@dataclass(frozen=True)
class ITRCall:
    sample_id: str
    molecule_id: str
    side: str
    itr_length: int
    covered_bases: int
    coverage_fraction: float
    terminal_state: str
    sgitr_retained: bool


@dataclass(frozen=True)
class ITRMoleculeSummary:
    sample_id: str
    molecule_id: str
    n_terminal_intervals_detected: int
    n_expected_terminals: int
    n_retained_terminals: int
    detected_only_mean_retention: float
    zero_filled_mean_retention: float
    itr_state: str


def call_itr_interval(interval: ITRInterval, cfg: AnalysisConfig = DEFAULT_CONFIG) -> ITRCall:
    frac = interval.coverage_fraction
    if frac >= cfg.intact_ITR_coverage_threshold:
        state = "intact"
    elif frac >= cfg.truncated_ITR_coverage_threshold:
        state = "truncated"
    else:
        state = "absent"
    return ITRCall(
        sample_id=interval.sample_id,
        molecule_id=interval.molecule_id,
        side=interval.side,
        itr_length=interval.itr_length,
        covered_bases=interval.covered_bases,
        coverage_fraction=round(frac, 6),
        terminal_state=state,
        sgitr_retained=frac >= cfg.sgITR_retained_terminal_ITR_threshold,
    )


def call_itr_intervals(intervals: Iterable[ITRInterval], cfg: AnalysisConfig = DEFAULT_CONFIG) -> list[ITRCall]:
    return [call_itr_interval(x, cfg) for x in intervals]


def summarize_itr_by_molecule(
    calls: Iterable[ITRCall],
    expected_terminals: int = 2,
    zero_fill: bool = True,
) -> list[ITRMoleculeSummary]:
    """Aggregate per-interval ITR calls to a per-molecule terminal-ITR summary.

    v0.2.0 fix: the manuscript distinguishes *detected-only* from *zero-filled*
    terminal-retention summaries (STAR Methods; Figure S6C reports the zero-filled
    median dropping from 0.569 to 0.017 under sgITR perturbation). v0.1.0 reported only
    a detected-only mean over the intervals physically present in the table, so it could
    not reproduce that headline number when one terminal interval was undetected and
    therefore absent from the table. We now report BOTH means and zero-fill undetected
    terminals up to ``expected_terminals`` (default 2: left + right).
    """
    ordered = sorted(calls, key=lambda c: (c.sample_id, c.molecule_id))
    summaries: list[ITRMoleculeSummary] = []
    for (sample_id, molecule_id), group in groupby(ordered, key=lambda c: (c.sample_id, c.molecule_id)):
        items = list(group)
        n_detected = len(items)
        n_expected = max(expected_terminals, n_detected)
        n_retained = sum(1 for item in items if item.sgitr_retained)
        detected_fracs = [x.coverage_fraction for x in items]
        detected_only_mean = mean(detected_fracs) if detected_fracs else 0.0
        if zero_fill:
            padded = detected_fracs + [0.0] * (n_expected - n_detected)
            zero_filled_mean = mean(padded) if padded else 0.0
        else:
            zero_filled_mean = detected_only_mean
        if n_retained >= 2:
            itr_state = "Dual-ITR"
        elif n_retained == 1:
            itr_state = "Single-ITR"
        else:
            itr_state = "No-ITR"
        summaries.append(
            ITRMoleculeSummary(
                sample_id=sample_id,
                molecule_id=molecule_id,
                n_terminal_intervals_detected=n_detected,
                n_expected_terminals=n_expected,
                n_retained_terminals=n_retained,
                detected_only_mean_retention=round(detected_only_mean, 6),
                zero_filled_mean_retention=round(zero_filled_mean, 6),
                itr_state=itr_state,
            )
        )
    return summaries


def summarize_itr_states(summaries: Iterable[ITRMoleculeSummary]) -> list[dict[str, object]]:
    counts: dict[tuple[str, str], int] = {}
    totals: dict[str, int] = {}
    for row in summaries:
        counts[(row.sample_id, row.itr_state)] = counts.get((row.sample_id, row.itr_state), 0) + 1
        totals[row.sample_id] = totals.get(row.sample_id, 0) + 1
    output = []
    for (sample_id, itr_state), n in sorted(counts.items()):
        denom = totals[sample_id]
        output.append(
            {"sample_id": sample_id, "itr_state": itr_state, "n": n, "denominator": denom, "fraction": round(n / denom, 6)}
        )
    return output
