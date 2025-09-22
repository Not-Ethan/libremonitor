"""Anomaly detection module for LibreMonitor.

Provides anomaly detection and trend analysis for sensor data:
- Z-score based outlier detection
- Control limits based anomaly detection
- Trend analysis using linear regression
- Process capability indices (Cp, Cpk)
"""

from dataclasses import dataclass
from typing import List, Optional, TYPE_CHECKING
from datetime import datetime
from enum import Enum
import statistics

if TYPE_CHECKING:
    from libremonitor.models.sensor import SensorReading

from libremonitor.analytics.spc import ControlLimits


class AnomalyType(Enum):
    """Type of detected anomaly."""
    OUT_OF_CONTROL = "out_of_control"
    TREND = "trend"
    SHIFT = "shift"
    OUTLIER = "outlier"
    MISSING_DATA = "missing_data"


class TrendDirection(Enum):
    """Direction of detected trend."""
    INCREASING = "increasing"
    DECREASING = "decreasing"
    STABLE = "stable"


@dataclass
class AnomalyResult:
    """Result of anomaly detection."""
    detected: bool
    anomaly_type: Optional[AnomalyType]
    severity: str  # "low", "medium", "high", "critical"
    timestamp: datetime
    value: float
    expected_range: tuple[float, float]
    description: str
    sensor_id: str


@dataclass
class TrendResult:
    """Result of trend analysis."""
    direction: TrendDirection
    slope: float
    r_squared: float  # Correlation coefficient
    significant: bool  # Statistically significant trend
    num_points: int


def _compute_z_score(value: float, mean: float, std: float) -> float:
    """Compute z-score for a value."""
    if std == 0:
        return 0.0
    return abs((value - mean) / std)


def _determine_severity(z_score: float, deviation_ratio: float) -> str:
    """Determine severity based on z-score or deviation from limits."""
    if deviation_ratio > 3.0 or z_score > 5.0:
        return "critical"
    elif deviation_ratio > 2.0 or z_score > 4.0:
        return "high"
    elif deviation_ratio > 1.0 or z_score > 3.0:
        return "medium"
    return "low"


def _linear_regression(values: List[float]) -> tuple[float, float, float]:
    """Perform linear regression on values.

    Returns: (slope, intercept, r_squared)
    """
    n = len(values)
    if n < 2:
        return 0.0, 0.0, 0.0

    # x values are indices 0, 1, 2, ...
    x_values = list(range(n))
    x_mean = sum(x_values) / n
    y_mean = sum(values) / n

    # Compute slope and intercept
    numerator = sum((x - x_mean) * (y - y_mean) for x, y in zip(x_values, values))
    denominator = sum((x - x_mean) ** 2 for x in x_values)

    if denominator == 0:
        return 0.0, y_mean, 0.0

    slope = numerator / denominator
    intercept = y_mean - slope * x_mean

    # Compute R-squared
    y_pred = [slope * x + intercept for x in x_values]
    ss_res = sum((y - yp) ** 2 for y, yp in zip(values, y_pred))
    ss_tot = sum((y - y_mean) ** 2 for y in values)

    if ss_tot == 0:
        r_squared = 1.0 if ss_res == 0 else 0.0
    else:
        r_squared = 1 - (ss_res / ss_tot)

    return slope, intercept, r_squared


class AnomalyDetector:
    """Detects anomalies in sensor data."""

    def __init__(
        self,
        z_threshold: float = 3.0,
        trend_window: int = 10
    ) -> None:
        """Initialize detector with thresholds."""
        self.z_threshold = z_threshold
        self.trend_window = trend_window

    def detect_outlier(
        self,
        value: float,
        historical_values: List[float]
    ) -> AnomalyResult:
        """Detect if value is an outlier using z-score."""
        if len(historical_values) < 2:
            return AnomalyResult(
                detected=False,
                anomaly_type=None,
                severity="low",
                timestamp=datetime.now(),
                value=value,
                expected_range=(value, value),
                description="Insufficient historical data",
                sensor_id=""
            )

        mean = statistics.mean(historical_values)
        std = statistics.stdev(historical_values)
        z_score = _compute_z_score(value, mean, std)

        detected = z_score > self.z_threshold
        expected_low = mean - self.z_threshold * std
        expected_high = mean + self.z_threshold * std

        return AnomalyResult(
            detected=detected,
            anomaly_type=AnomalyType.OUTLIER if detected else None,
            severity=_determine_severity(z_score, z_score / self.z_threshold) if detected else "low",
            timestamp=datetime.now(),
            value=value,
            expected_range=(expected_low, expected_high),
            description=f"Z-score: {z_score:.2f}, threshold: {self.z_threshold}" if detected else "",
            sensor_id=""
        )

    def detect_using_limits(
        self,
        value: float,
        limits: ControlLimits,
        sensor_id: str,
        timestamp: datetime
    ) -> AnomalyResult:
        """Detect anomaly using control limits."""
        detected = value < limits.lcl or value > limits.ucl
        expected_range = (limits.lcl, limits.ucl)

        if not detected:
            return AnomalyResult(
                detected=False,
                anomaly_type=None,
                severity="low",
                timestamp=timestamp,
                value=value,
                expected_range=expected_range,
                description="",
                sensor_id=sensor_id
            )

        # Calculate severity based on deviation
        center = limits.center_line
        half_range = (limits.ucl - limits.lcl) / 2.0 if limits.ucl != limits.lcl else 1.0
        deviation = abs(value - center)
        deviation_ratio = deviation / half_range if half_range > 0 else 0.0

        if value > limits.ucl:
            description = f"Value {value:.4f} exceeds UCL of {limits.ucl:.4f}"
        else:
            description = f"Value {value:.4f} below LCL of {limits.lcl:.4f}"

        return AnomalyResult(
            detected=True,
            anomaly_type=AnomalyType.OUT_OF_CONTROL,
            severity=_determine_severity(0, deviation_ratio),
            timestamp=timestamp,
            value=value,
            expected_range=expected_range,
            description=description,
            sensor_id=sensor_id
        )

    def analyze_recent_readings(
        self,
        readings: List["SensorReading"],
        limits: ControlLimits
    ) -> List[AnomalyResult]:
        """Analyze list of readings for anomalies."""
        results = []
        for reading in readings:
            result = self.detect_using_limits(
                value=reading.value,
                limits=limits,
                sensor_id=reading.sensor_id,
                timestamp=reading.timestamp
            )
            if result.detected:
                results.append(result)
        return results


class TrendAnalyzer:
    """Analyzes trends in sensor data."""

    def __init__(self, min_points: int = 5) -> None:
        """Initialize analyzer with minimum data points."""
        self.min_points = min_points

    def analyze_trend(self, values: List[float]) -> TrendResult:
        """Analyze trend using linear regression."""
        n = len(values)
        if n < self.min_points:
            return TrendResult(
                direction=TrendDirection.STABLE,
                slope=0.0,
                r_squared=0.0,
                significant=False,
                num_points=n
            )

        slope, intercept, r_squared = _linear_regression(values)

        # Determine direction and significance
        # A slope is significant if R-squared is high enough and slope is non-trivial
        significant = r_squared > 0.7 and abs(slope) > 0.001

        if abs(slope) < 0.001:
            direction = TrendDirection.STABLE
        elif slope > 0:
            direction = TrendDirection.INCREASING
        else:
            direction = TrendDirection.DECREASING

        return TrendResult(
            direction=direction,
            slope=slope,
            r_squared=r_squared,
            significant=significant,
            num_points=n
        )

    def detect_shift(
        self,
        values: List[float],
        baseline_mean: float,
        threshold_stddev: float = 2.0
    ) -> bool:
        """Detect process shift from baseline."""
        if len(values) < 2:
            return False

        # Use the latter half of the data (more recent) to detect shift
        # This is more robust when the shift happens partway through
        n = len(values)
        recent_values = values[n // 2:] if n >= 4 else values

        recent_mean = statistics.mean(recent_values)

        # Compute within-group std (smaller segments to avoid inflating std due to shift)
        # Use a robust estimate based on smaller windows
        if n >= 4:
            # Use std of differences to estimate process variation
            diffs = [abs(values[i] - values[i-1]) for i in range(1, n)]
            estimated_std = statistics.mean(diffs) / 1.128 if diffs else 0.1  # d2 constant for n=2
        else:
            estimated_std = statistics.stdev(values) if len(values) >= 2 else 0.1

        threshold = threshold_stddev * estimated_std if estimated_std > 0 else threshold_stddev * 0.1

        return abs(recent_mean - baseline_mean) > threshold

    def calculate_process_capability(
        self,
        values: List[float],
        usl: float,
        lsl: float
    ) -> dict:
        """Calculate Cp and Cpk indices.

        Returns:
            {"cp": float, "cpk": float, "capable": bool}
        """
        if len(values) < 2:
            return {"cp": 0.0, "cpk": 0.0, "capable": False}

        mean = statistics.mean(values)
        std = statistics.stdev(values)

        if std == 0:
            # No variation - technically infinite capability
            return {"cp": float('inf'), "cpk": float('inf'), "capable": True}

        # Cp = (USL - LSL) / (6 * sigma)
        cp = (usl - lsl) / (6 * std)

        # Cpk = min(Cpu, Cpl)
        # Cpu = (USL - mean) / (3 * sigma)
        # Cpl = (mean - LSL) / (3 * sigma)
        cpu = (usl - mean) / (3 * std)
        cpl = (mean - lsl) / (3 * std)
        cpk = min(cpu, cpl)

        # Process is capable if Cpk >= 1.33
        capable = cpk >= 1.33

        return {"cp": cp, "cpk": cpk, "capable": capable}


def log_anomaly_to_audit(anomaly: AnomalyResult) -> None:
    """Log anomaly detection to audit trail."""
    try:
        from libremonitor.database.connection import get_session
        from libremonitor.database.queries import AuditQueries
        from libremonitor.models.audit import AuditEntry, AuditAction

        with get_session() as session:
            entry = AuditEntry(
                action=AuditAction.ANOMALY_DETECTED,
                entity_type="sensor_reading",
                entity_id=anomaly.sensor_id,
                user_id="system",
                details=f"{anomaly.description} | Severity: {anomaly.severity} | Value: {anomaly.value}"
            )
            AuditQueries.create_audit_entry(session, entry)
    except ImportError:
        # Database module not available, skip logging
        pass
