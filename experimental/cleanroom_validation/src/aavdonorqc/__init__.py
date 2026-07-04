"""AAV donor structural QC helper package.

This package provides small, auditable modules for the manuscript's AAV donor
input-to-output structural QC logic. It is designed for reviewer/student testing
and for wrapping validated alignment outputs, not for redistributing large raw
sequencing datasets or external references.
"""

from .config import DEFAULT_CONFIG, AnalysisConfig

__all__ = ["AnalysisConfig", "DEFAULT_CONFIG"]
__version__ = "0.2.0"
