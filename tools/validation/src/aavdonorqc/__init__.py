"""Release-support validation utilities for the AAV donor QC code release.

This package is limited to package integrity checks, manifest checks, toy smoke
tests, and optional table-level comparison. It is not the authoritative
manuscript-generating workflow.
"""

from .config import DEFAULT_CONFIG, AnalysisConfig

__all__ = ["AnalysisConfig", "DEFAULT_CONFIG"]
__version__ = "0.2.0-release-support"
