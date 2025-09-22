"""LibreMonitor Analytics Module.

Provides Statistical Process Control (SPC) and anomaly detection
for manufacturing process monitoring.
"""

from libremonitor.analytics.spc import (
    ControlChart,
    ControlLimits,
    SPCCalculator,
    calculate_control_limits,
)
from libremonitor.analytics.anomaly import (
    AnomalyDetector,
    AnomalyResult,
    TrendAnalyzer,
)

__all__ = [
    "ControlChart",
    "ControlLimits",
    "SPCCalculator",
    "calculate_control_limits",
    "AnomalyDetector",
    "AnomalyResult",
    "TrendAnalyzer",
]
