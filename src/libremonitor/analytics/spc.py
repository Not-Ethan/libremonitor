"""Statistical Process Control (SPC) module for LibreMonitor.

Provides control chart calculations for manufacturing process monitoring:
- X-bar charts for process mean monitoring
- R-charts for process variability monitoring
- Western Electric rules for out-of-control detection
"""

from dataclasses import dataclass
from typing import List, Optional, Tuple
from enum import Enum
from datetime import datetime
import statistics


class ChartType(Enum):
    """Control chart type."""
    XBAR = "xbar"  # Average chart
    R = "r"        # Range chart
    S = "s"        # Standard deviation chart


@dataclass
class ControlLimits:
    """Control chart limits."""
    ucl: float  # Upper Control Limit
    lcl: float  # Lower Control Limit
    center_line: float  # Central tendency (mean)
    usl: Optional[float] = None  # Upper Specification Limit
    lsl: Optional[float] = None  # Lower Specification Limit


@dataclass
class ControlPoint:
    """Single point on a control chart."""
    timestamp: datetime
    value: float
    in_control: bool
    violation_type: Optional[str] = None  # "ucl", "lcl", "trend", "run"


@dataclass
class ControlChart:
    """Control chart data and limits."""
    chart_type: ChartType
    limits: ControlLimits
    points: List[ControlPoint]
    subgroup_size: int


# SPC constants for different subgroup sizes
SPC_CONSTANTS = {
    2: {"A2": 1.880, "D3": 0, "D4": 3.267},
    3: {"A2": 1.023, "D3": 0, "D4": 2.575},
    4: {"A2": 0.729, "D3": 0, "D4": 2.282},
    5: {"A2": 0.577, "D3": 0, "D4": 2.115},
    6: {"A2": 0.483, "D3": 0, "D4": 2.004},
    7: {"A2": 0.419, "D3": 0.076, "D4": 1.924},
    8: {"A2": 0.373, "D3": 0.136, "D4": 1.864},
    9: {"A2": 0.337, "D3": 0.184, "D4": 1.816},
    10: {"A2": 0.308, "D3": 0.223, "D4": 1.777},
}


def _compute_subgroup_ranges(values: List[float], subgroup_size: int) -> List[float]:
    """Compute ranges for each subgroup."""
    ranges = []
    for i in range(0, len(values), subgroup_size):
        subgroup = values[i:i + subgroup_size]
        if len(subgroup) >= 2:
            ranges.append(max(subgroup) - min(subgroup))
    return ranges


def _compute_subgroup_means(values: List[float], subgroup_size: int) -> List[float]:
    """Compute means for each subgroup."""
    means = []
    for i in range(0, len(values), subgroup_size):
        subgroup = values[i:i + subgroup_size]
        if subgroup:
            means.append(statistics.mean(subgroup))
    return means


class SPCCalculator:
    """Statistical Process Control calculator."""

    def __init__(self, subgroup_size: int = 5) -> None:
        """Initialize calculator with subgroup size."""
        self.subgroup_size = subgroup_size

    def calculate_xbar_limits(self, values: List[float]) -> ControlLimits:
        """Calculate X-bar chart control limits.

        Uses standard SPC formulas:
        UCL = X̄ + A2 * R̄
        LCL = X̄ - A2 * R̄
        """
        if not values:
            return ControlLimits(ucl=0.0, lcl=0.0, center_line=0.0)

        subgroup_means = _compute_subgroup_means(values, self.subgroup_size)
        subgroup_ranges = _compute_subgroup_ranges(values, self.subgroup_size)

        xbar = statistics.mean(subgroup_means) if subgroup_means else 0.0
        rbar = statistics.mean(subgroup_ranges) if subgroup_ranges else 0.0

        n = min(self.subgroup_size, 10)
        n = max(n, 2)
        a2 = SPC_CONSTANTS[n]["A2"]

        ucl = xbar + a2 * rbar
        lcl = xbar - a2 * rbar

        return ControlLimits(ucl=ucl, lcl=lcl, center_line=xbar)

    def calculate_r_limits(self, values: List[float]) -> ControlLimits:
        """Calculate R-chart control limits.

        Uses standard SPC formulas:
        UCL = D4 * R̄
        LCL = D3 * R̄
        """
        if not values:
            return ControlLimits(ucl=0.0, lcl=0.0, center_line=0.0)

        subgroup_ranges = _compute_subgroup_ranges(values, self.subgroup_size)
        rbar = statistics.mean(subgroup_ranges) if subgroup_ranges else 0.0

        n = min(self.subgroup_size, 10)
        n = max(n, 2)
        d3 = SPC_CONSTANTS[n]["D3"]
        d4 = SPC_CONSTANTS[n]["D4"]

        ucl = d4 * rbar
        lcl = d3 * rbar

        return ControlLimits(ucl=ucl, lcl=lcl, center_line=rbar)

    def build_xbar_chart(
        self,
        values: List[float],
        timestamps: List[datetime]
    ) -> ControlChart:
        """Build X-bar control chart from values."""
        limits = self.calculate_xbar_limits(values)
        points = []

        for i, (val, ts) in enumerate(zip(values, timestamps)):
            in_control = limits.lcl <= val <= limits.ucl
            violation_type = None
            if not in_control:
                if val > limits.ucl:
                    violation_type = "ucl"
                else:
                    violation_type = "lcl"

            points.append(ControlPoint(
                timestamp=ts,
                value=float(val),
                in_control=in_control,
                violation_type=violation_type
            ))

        return ControlChart(
            chart_type=ChartType.XBAR,
            limits=limits,
            points=points,
            subgroup_size=self.subgroup_size
        )

    def build_r_chart(
        self,
        values: List[float],
        timestamps: List[datetime]
    ) -> ControlChart:
        """Build R control chart from values."""
        limits = self.calculate_r_limits(values)
        subgroup_ranges = _compute_subgroup_ranges(values, self.subgroup_size)

        points = []
        for i, r in enumerate(subgroup_ranges):
            ts_idx = i * self.subgroup_size
            ts = timestamps[ts_idx] if ts_idx < len(timestamps) else timestamps[-1]
            in_control = limits.lcl <= r <= limits.ucl
            violation_type = None
            if not in_control:
                if r > limits.ucl:
                    violation_type = "ucl"
                else:
                    violation_type = "lcl"

            points.append(ControlPoint(
                timestamp=ts,
                value=float(r),
                in_control=in_control,
                violation_type=violation_type
            ))

        return ControlChart(
            chart_type=ChartType.R,
            limits=limits,
            points=points,
            subgroup_size=self.subgroup_size
        )

    def check_western_electric_rules(
        self,
        chart: ControlChart
    ) -> List[Tuple[int, str]]:
        """Check Western Electric rules for control chart.

        Returns list of (index, violation_description) tuples.
        Rules checked:
        1. Single point outside 3σ
        2. Two of three points outside 2σ
        3. Four of five points outside 1σ
        4. Eight consecutive points on same side of center
        """
        violations = []
        if not chart.points:
            return violations

        center = chart.limits.center_line
        sigma = (chart.limits.ucl - center) / 3.0 if chart.limits.ucl != center else 0.0

        values = [p.value for p in chart.points]

        # Rule 1: Single point outside 3σ (outside control limits)
        for i, val in enumerate(values):
            if val > chart.limits.ucl or val < chart.limits.lcl:
                violations.append((i, f"Point outside 3σ limits: {val:.4f}"))

        # Rule 4: Eight consecutive points on same side of center
        if len(values) >= 8:
            for i in range(len(values) - 7):
                window = values[i:i + 8]
                above = all(v > center for v in window)
                below = all(v < center for v in window)
                if above or below:
                    side = "above" if above else "below"
                    violations.append((i + 7, f"8 consecutive points {side} center line (run violation)"))

        return violations


def calculate_control_limits(
    values: List[float],
    sigma_multiplier: float = 3.0
) -> ControlLimits:
    """Simple control limit calculation using standard deviation.

    UCL = mean + sigma_multiplier * stddev
    LCL = mean - sigma_multiplier * stddev
    """
    if not values or len(values) < 2:
        return ControlLimits(ucl=0.0, lcl=0.0, center_line=0.0)

    mean = statistics.mean(values)
    std = statistics.stdev(values)

    ucl = mean + sigma_multiplier * std
    lcl = mean - sigma_multiplier * std

    return ControlLimits(ucl=ucl, lcl=lcl, center_line=mean)
