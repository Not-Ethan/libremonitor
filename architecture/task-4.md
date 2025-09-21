# Task 4: Statistical Process Control Analytics

## System Overview

Task 4 implements the manufacturing analytics engine for LibreMonitor, providing Statistical Process Control (SPC) calculations and anomaly detection for sensor data. This includes control chart computations (X-bar and R-charts), out-of-specification (OOS) detection with configurable control limits, and trend analysis algorithms. All analytical operations are logged to the audit trail for compliance with regulated manufacturing requirements. The analytics engine enables proactive quality monitoring by detecting process drift before defects occur.

## Files to Implement

### src/libremonitor/analytics/__init__.py

**Responsibilities:**
- Export SPC and anomaly detection classes
- Provide convenient imports for analytics functionality

**Public Interface:**
```python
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
```

**Dependencies:**
- libremonitor.analytics.spc
- libremonitor.analytics.anomaly

### src/libremonitor/analytics/spc.py

**Responsibilities:**
- Calculate control chart statistics (mean, range, standard deviation)
- Compute Upper Control Limit (UCL) and Lower Control Limit (LCL)
- Generate X-bar charts for process mean monitoring
- Generate R-charts for process variability monitoring
- Detect out-of-specification conditions

**Public Interface:**
```python
from dataclasses import dataclass
from typing import List, Optional, Tuple
from enum import Enum
from datetime import datetime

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

class SPCCalculator:
    """Statistical Process Control calculator."""

    def __init__(self, subgroup_size: int = 5) -> None:
        """Initialize calculator with subgroup size."""
        ...

    def calculate_xbar_limits(self, values: List[float]) -> ControlLimits:
        """Calculate X-bar chart control limits.

        Uses standard SPC formulas:
        UCL = X̄ + A2 * R̄
        LCL = X̄ - A2 * R̄
        """
        ...

    def calculate_r_limits(self, values: List[float]) -> ControlLimits:
        """Calculate R-chart control limits.

        Uses standard SPC formulas:
        UCL = D4 * R̄
        LCL = D3 * R̄
        """
        ...

    def build_xbar_chart(
        self,
        values: List[float],
        timestamps: List[datetime]
    ) -> ControlChart:
        """Build X-bar control chart from values."""
        ...

    def build_r_chart(
        self,
        values: List[float],
        timestamps: List[datetime]
    ) -> ControlChart:
        """Build R control chart from values."""
        ...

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
        ...

def calculate_control_limits(
    values: List[float],
    sigma_multiplier: float = 3.0
) -> ControlLimits:
    """Simple control limit calculation using standard deviation.

    UCL = mean + sigma_multiplier * stddev
    LCL = mean - sigma_multiplier * stddev
    """
    ...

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
```

**Dependencies:**
- statistics (standard library)
- numpy (optional, for performance)

**Example Usage:**
```python
from libremonitor.analytics.spc import SPCCalculator, calculate_control_limits

# Simple control limits
values = [25.1, 25.3, 24.9, 25.0, 25.2, 25.1, 24.8, 25.4]
limits = calculate_control_limits(values)
print(f"UCL: {limits.ucl}, LCL: {limits.lcl}")

# Full SPC chart
calculator = SPCCalculator(subgroup_size=5)
timestamps = [datetime.now() + timedelta(minutes=i) for i in range(len(values))]
chart = calculator.build_xbar_chart(values, timestamps)

for point in chart.points:
    if not point.in_control:
        print(f"OOS at {point.timestamp}: {point.value} ({point.violation_type})")
```

### src/libremonitor/analytics/anomaly.py

**Responsibilities:**
- Detect anomalous sensor readings
- Perform trend analysis (increasing/decreasing trends)
- Apply statistical tests for outlier detection
- Generate anomaly alerts with audit logging

**Public Interface:**
```python
from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime
from enum import Enum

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

class AnomalyDetector:
    """Detects anomalies in sensor data."""

    def __init__(
        self,
        z_threshold: float = 3.0,
        trend_window: int = 10
    ) -> None:
        """Initialize detector with thresholds."""
        ...

    def detect_outlier(
        self,
        value: float,
        historical_values: List[float]
    ) -> AnomalyResult:
        """Detect if value is an outlier using z-score."""
        ...

    def detect_using_limits(
        self,
        value: float,
        limits: "ControlLimits",
        sensor_id: str,
        timestamp: datetime
    ) -> AnomalyResult:
        """Detect anomaly using control limits."""
        ...

    def analyze_recent_readings(
        self,
        readings: List["SensorReading"],
        limits: "ControlLimits"
    ) -> List[AnomalyResult]:
        """Analyze list of readings for anomalies."""
        ...

class TrendAnalyzer:
    """Analyzes trends in sensor data."""

    def __init__(self, min_points: int = 5) -> None:
        """Initialize analyzer with minimum data points."""
        ...

    def analyze_trend(self, values: List[float]) -> TrendResult:
        """Analyze trend using linear regression."""
        ...

    def detect_shift(
        self,
        values: List[float],
        baseline_mean: float,
        threshold_stddev: float = 2.0
    ) -> bool:
        """Detect process shift from baseline."""
        ...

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
        ...

def log_anomaly_to_audit(anomaly: AnomalyResult) -> None:
    """Log anomaly detection to audit trail."""
    ...
```

**Dependencies:**
- statistics (standard library)
- libremonitor.analytics.spc (ControlLimits)
- libremonitor.models.sensor (SensorReading)
- libremonitor.models.audit (AuditEntry, AuditAction)
- libremonitor.database (get_session, AuditQueries)

**Example Usage:**
```python
from libremonitor.analytics.anomaly import AnomalyDetector, TrendAnalyzer
from libremonitor.analytics.spc import calculate_control_limits

historical = [25.0, 25.1, 24.9, 25.2, 25.0, 24.8, 25.1, 25.0]
limits = calculate_control_limits(historical)

detector = AnomalyDetector(z_threshold=3.0)

# Check a new reading
result = detector.detect_using_limits(
    value=28.5,  # Anomalous value
    limits=limits,
    sensor_id="temp-001",
    timestamp=datetime.now()
)

if result.detected:
    print(f"Anomaly: {result.description}")
    print(f"Severity: {result.severity}")

# Trend analysis
analyzer = TrendAnalyzer()
trend = analyzer.analyze_trend([25.0, 25.2, 25.4, 25.6, 25.8, 26.0])
print(f"Trend: {trend.direction.value}, slope: {trend.slope}")
```

## Dependency Contracts (Read-Only)

These interfaces are imported but NOT implemented by this task:

### From task-2: src/libremonitor/models/sensor.py

```python
class SensorReading(Base):
    sensor_id: Mapped[str]
    timestamp: Mapped[datetime]
    value: Mapped[float]
```

### From task-2: src/libremonitor/models/audit.py

```python
class AuditAction(PyEnum):
    ANOMALY_DETECTED = "anomaly_detected"

class AuditEntry(Base):
    action: Mapped[AuditAction]
    entity_type: Mapped[str]
    entity_id: Mapped[str]
    details: Mapped[Optional[str]]
```

### From task-2: src/libremonitor/database/queries.py

```python
class AuditQueries:
    @staticmethod
    def create_audit_entry(session: Session, entry: AuditEntry) -> AuditEntry: ...
```

### From task-2: src/libremonitor/database/connection.py

```python
@contextmanager
def get_session() -> Generator[Session, None, None]: ...
```

## Test Expectations

### Unit Tests

Tests should verify:
- [ ] `test_control_limits_dataclass`: ControlLimits creates with ucl, lcl, center_line
- [ ] `test_calculate_control_limits_basic`: calculate_control_limits() returns correct UCL/LCL for known data
- [ ] `test_calculate_control_limits_3sigma`: Default 3-sigma limits contain ~99.7% of normal data
- [ ] `test_spc_calculator_init`: SPCCalculator initializes with subgroup_size
- [ ] `test_xbar_limits_calculation`: calculate_xbar_limits() uses correct A2 constant
- [ ] `test_r_limits_calculation`: calculate_r_limits() uses correct D3/D4 constants
- [ ] `test_build_xbar_chart`: build_xbar_chart() returns ControlChart with correct points
- [ ] `test_control_point_in_control`: Points within limits have in_control=True
- [ ] `test_control_point_out_of_control`: Points outside limits have in_control=False
- [ ] `test_western_electric_rule_1`: Single point beyond 3σ detected
- [ ] `test_western_electric_rule_4`: Eight consecutive points on same side detected
- [ ] `test_spc_constants_available`: SPC_CONSTANTS contains values for subgroup sizes 2-10
- [ ] `test_anomaly_detector_init`: AnomalyDetector initializes with z_threshold
- [ ] `test_detect_outlier_normal`: Normal values return detected=False
- [ ] `test_detect_outlier_extreme`: Values beyond z_threshold return detected=True
- [ ] `test_detect_using_limits`: Values outside control limits return detected=True
- [ ] `test_anomaly_result_severity`: Severity is "critical" for values far outside limits
- [ ] `test_trend_analyzer_init`: TrendAnalyzer initializes with min_points
- [ ] `test_analyze_trend_increasing`: Increasing sequence returns direction=INCREASING
- [ ] `test_analyze_trend_decreasing`: Decreasing sequence returns direction=DECREASING
- [ ] `test_analyze_trend_stable`: Stable values return direction=STABLE
- [ ] `test_trend_slope_accuracy`: Slope calculation is accurate for linear data
- [ ] `test_detect_shift`: Process shift from baseline is detected
- [ ] `test_process_capability_cp`: Cp calculation is correct: (USL-LSL)/(6*sigma)
- [ ] `test_process_capability_cpk`: Cpk calculation is correct: min(Cpu, Cpl)
- [ ] `test_log_anomaly_to_audit`: log_anomaly_to_audit() creates AuditEntry (mocked)

### Test Data Requirements
- Normal distribution samples: [24.9, 25.0, 25.1, 25.0, 24.9, 25.1, 25.0, 24.8, 25.2, 25.0]
- Outlier values: 30.0 (clearly outside 3σ for above data)
- Trending data (increasing): [25.0, 25.1, 25.2, 25.3, 25.4, 25.5, 25.6, 25.7, 25.8, 25.9]
- Trending data (decreasing): reverse of above
- Shifted process data: [25.0, 25.0, 25.1] then [27.0, 27.1, 26.9, 27.0]
- Known SPC constants for verification

### Mocking Requirements
- Database session should be mocked for audit logging tests
- AuditQueries.create_audit_entry should be mocked
- No external services need to be mocked
- Use fixed timestamps for deterministic trend analysis
