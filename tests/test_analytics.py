"""Tests for SPC analytics and anomaly detection modules."""

from datetime import datetime, timezone, timedelta

import pytest

from libremonitor.analytics.spc import (
    ChartType,
    ControlChart,
    ControlLimits,
    ControlPoint,
    SPCCalculator,
    SPC_CONSTANTS,
    calculate_control_limits,
    _compute_subgroup_means,
    _compute_subgroup_ranges,
)
from libremonitor.analytics.anomaly import (
    AnomalyDetector,
    AnomalyResult,
    AnomalyType,
    TrendAnalyzer,
    TrendDirection,
    TrendResult,
    _compute_z_score,
    _determine_severity,
    _linear_regression,
)


class TestControlLimits:
    """Tests for ControlLimits dataclass."""

    def test_basic_limits(self):
        """Test basic control limits."""
        limits = ControlLimits(ucl=30.0, lcl=20.0, center_line=25.0)
        assert limits.ucl == 30.0
        assert limits.lcl == 20.0
        assert limits.center_line == 25.0
        assert limits.usl is None
        assert limits.lsl is None

    def test_specification_limits(self):
        """Test control limits with specification limits."""
        limits = ControlLimits(
            ucl=30.0, lcl=20.0, center_line=25.0, usl=35.0, lsl=15.0
        )
        assert limits.usl == 35.0
        assert limits.lsl == 15.0


class TestSubgroupCalculations:
    """Tests for subgroup calculation functions."""

    def test_compute_subgroup_means(self):
        """Test subgroup mean calculation."""
        values = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        means = _compute_subgroup_means(values, subgroup_size=5)

        assert len(means) == 2
        assert means[0] == 3.0  # mean of [1,2,3,4,5]
        assert means[1] == 8.0  # mean of [6,7,8,9,10]

    def test_compute_subgroup_ranges(self):
        """Test subgroup range calculation."""
        values = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        ranges = _compute_subgroup_ranges(values, subgroup_size=5)

        assert len(ranges) == 2
        assert ranges[0] == 4.0  # range of [1,2,3,4,5] = 5-1 = 4
        assert ranges[1] == 4.0  # range of [6,7,8,9,10] = 10-6 = 4

    def test_compute_subgroup_ranges_insufficient_data(self):
        """Test range calculation with insufficient subgroup data."""
        values = [1]  # Only one value
        ranges = _compute_subgroup_ranges(values, subgroup_size=5)
        assert len(ranges) == 0  # Need at least 2 values for range


class TestSPCCalculator:
    """Tests for SPCCalculator class."""

    @pytest.fixture
    def calculator(self):
        """Create SPC calculator with default subgroup size."""
        return SPCCalculator(subgroup_size=5)

    def test_init_default_subgroup(self):
        """Test default subgroup size."""
        calc = SPCCalculator()
        assert calc.subgroup_size == 5

    def test_init_custom_subgroup(self):
        """Test custom subgroup size."""
        calc = SPCCalculator(subgroup_size=3)
        assert calc.subgroup_size == 3

    def test_calculate_xbar_limits_empty(self, calculator):
        """Test X-bar limits with empty data."""
        limits = calculator.calculate_xbar_limits([])
        assert limits.ucl == 0.0
        assert limits.lcl == 0.0
        assert limits.center_line == 0.0

    def test_calculate_xbar_limits(self, calculator):
        """Test X-bar limit calculation."""
        # 20 values, 4 subgroups of 5
        values = [25.0] * 20  # Constant values
        limits = calculator.calculate_xbar_limits(values)

        assert limits.center_line == 25.0
        # With no variation, R-bar = 0, so UCL = LCL = center
        assert limits.ucl == 25.0
        assert limits.lcl == 25.0

    def test_calculate_xbar_limits_with_variation(self, calculator):
        """Test X-bar limits with varying data."""
        # Create data with some variation
        values = [24, 25, 26, 24, 25, 25, 26, 24, 25, 26]
        limits = calculator.calculate_xbar_limits(values)

        assert limits.center_line > 0
        assert limits.ucl > limits.center_line
        assert limits.lcl < limits.center_line

    def test_calculate_r_limits_empty(self, calculator):
        """Test R-chart limits with empty data."""
        limits = calculator.calculate_r_limits([])
        assert limits.ucl == 0.0
        assert limits.lcl == 0.0
        assert limits.center_line == 0.0

    def test_calculate_r_limits(self, calculator):
        """Test R-chart limit calculation."""
        values = [24, 25, 26, 24, 25, 25, 26, 24, 25, 26]
        limits = calculator.calculate_r_limits(values)

        # D4 for n=5 is 2.115, D3 is 0
        assert limits.center_line > 0  # R-bar
        assert limits.ucl > 0
        assert limits.lcl == 0  # D3=0 for n=5

    def test_build_xbar_chart(self, calculator):
        """Test building X-bar control chart."""
        values = [24.0, 25.0, 26.0, 25.0, 24.0]
        timestamps = [
            datetime(2024, 1, 15, 10, i, tzinfo=timezone.utc) for i in range(5)
        ]

        chart = calculator.build_xbar_chart(values, timestamps)

        assert chart.chart_type == ChartType.XBAR
        assert chart.subgroup_size == 5
        assert len(chart.points) == 5
        assert chart.limits is not None

    def test_build_xbar_chart_detects_violations(self, calculator):
        """Test X-bar chart detects out-of-control points."""
        # Create data with an outlier
        values = [25.0, 25.0, 25.0, 25.0, 25.0, 100.0, 25.0, 25.0, 25.0, 25.0]
        timestamps = [
            datetime(2024, 1, 15, 10, i, tzinfo=timezone.utc) for i in range(10)
        ]

        chart = calculator.build_xbar_chart(values, timestamps)

        # The outlier should be marked as out of control
        outlier_point = chart.points[5]
        assert outlier_point.value == 100.0
        assert outlier_point.in_control is False
        assert outlier_point.violation_type == "ucl"

    def test_build_r_chart(self, calculator):
        """Test building R control chart."""
        values = [24.0, 25.0, 26.0, 25.0, 24.0, 25.0, 26.0, 24.0, 25.0, 26.0]
        timestamps = [
            datetime(2024, 1, 15, 10, i, tzinfo=timezone.utc) for i in range(10)
        ]

        chart = calculator.build_r_chart(values, timestamps)

        assert chart.chart_type == ChartType.R
        assert chart.subgroup_size == 5
        # 2 subgroups = 2 range points
        assert len(chart.points) == 2

    def test_check_western_electric_rules_empty(self, calculator):
        """Test Western Electric rules with empty chart."""
        chart = ControlChart(
            chart_type=ChartType.XBAR,
            limits=ControlLimits(ucl=30, lcl=20, center_line=25),
            points=[],
            subgroup_size=5,
        )
        violations = calculator.check_western_electric_rules(chart)
        assert violations == []

    def test_check_western_electric_rule1_violation(self, calculator):
        """Test Western Electric Rule 1: point outside 3-sigma."""
        limits = ControlLimits(ucl=30.0, lcl=20.0, center_line=25.0)
        points = [
            ControlPoint(
                timestamp=datetime.now(timezone.utc),
                value=35.0,  # Outside UCL
                in_control=False,
                violation_type="ucl",
            )
        ]
        chart = ControlChart(
            chart_type=ChartType.XBAR,
            limits=limits,
            points=points,
            subgroup_size=5,
        )

        violations = calculator.check_western_electric_rules(chart)
        assert len(violations) >= 1
        assert "3σ" in violations[0][1]

    def test_check_western_electric_rule4_violation(self, calculator):
        """Test Western Electric Rule 4: 8 consecutive points on one side."""
        limits = ControlLimits(ucl=30.0, lcl=20.0, center_line=25.0)
        # 8 points all above center line (26)
        points = [
            ControlPoint(
                timestamp=datetime.now(timezone.utc),
                value=26.0,
                in_control=True,
            )
            for _ in range(8)
        ]
        chart = ControlChart(
            chart_type=ChartType.XBAR,
            limits=limits,
            points=points,
            subgroup_size=5,
        )

        violations = calculator.check_western_electric_rules(chart)
        assert any("8 consecutive" in v[1] for v in violations)


class TestCalculateControlLimits:
    """Tests for calculate_control_limits convenience function."""

    def test_empty_values(self):
        """Test with empty values."""
        limits = calculate_control_limits([])
        assert limits.ucl == 0.0
        assert limits.lcl == 0.0
        assert limits.center_line == 0.0

    def test_single_value(self):
        """Test with single value."""
        limits = calculate_control_limits([25.0])
        assert limits.ucl == 0.0
        assert limits.lcl == 0.0
        assert limits.center_line == 0.0

    def test_normal_calculation(self):
        """Test normal control limit calculation."""
        values = [24.0, 25.0, 26.0, 25.0, 24.0]
        limits = calculate_control_limits(values)

        assert limits.center_line == 24.8  # mean
        assert limits.ucl > limits.center_line
        assert limits.lcl < limits.center_line

    def test_custom_sigma_multiplier(self):
        """Test with custom sigma multiplier."""
        values = [24.0, 25.0, 26.0, 25.0, 24.0]
        limits_3sigma = calculate_control_limits(values, sigma_multiplier=3.0)
        limits_2sigma = calculate_control_limits(values, sigma_multiplier=2.0)

        # 2-sigma limits should be tighter
        assert limits_2sigma.ucl < limits_3sigma.ucl
        assert limits_2sigma.lcl > limits_3sigma.lcl


class TestZScoreCalculation:
    """Tests for z-score calculation."""

    def test_compute_z_score_normal(self):
        """Test normal z-score calculation."""
        z = _compute_z_score(30.0, mean=25.0, std=2.5)
        assert z == 2.0

    def test_compute_z_score_zero_std(self):
        """Test z-score with zero standard deviation."""
        z = _compute_z_score(30.0, mean=25.0, std=0.0)
        assert z == 0.0

    def test_compute_z_score_negative(self):
        """Test z-score returns absolute value."""
        z = _compute_z_score(20.0, mean=25.0, std=2.5)
        assert z == 2.0  # Absolute value


class TestDetermineSeverity:
    """Tests for severity determination."""

    def test_severity_low(self):
        """Test low severity."""
        assert _determine_severity(2.0, 0.5) == "low"

    def test_severity_medium(self):
        """Test medium severity."""
        assert _determine_severity(3.5, 1.5) == "medium"

    def test_severity_high(self):
        """Test high severity."""
        assert _determine_severity(4.5, 2.5) == "high"

    def test_severity_critical(self):
        """Test critical severity."""
        assert _determine_severity(5.5, 3.5) == "critical"


class TestLinearRegression:
    """Tests for linear regression function."""

    def test_regression_insufficient_data(self):
        """Test regression with insufficient data."""
        slope, intercept, r_squared = _linear_regression([5.0])
        assert slope == 0.0
        assert intercept == 0.0
        assert r_squared == 0.0

    def test_regression_increasing_trend(self):
        """Test regression with increasing values."""
        values = [1.0, 2.0, 3.0, 4.0, 5.0]
        slope, intercept, r_squared = _linear_regression(values)

        assert slope == 1.0
        assert intercept == 1.0
        assert r_squared == 1.0  # Perfect fit

    def test_regression_decreasing_trend(self):
        """Test regression with decreasing values."""
        values = [5.0, 4.0, 3.0, 2.0, 1.0]
        slope, intercept, r_squared = _linear_regression(values)

        assert slope == -1.0
        assert r_squared == 1.0

    def test_regression_constant_values(self):
        """Test regression with constant values."""
        values = [5.0, 5.0, 5.0, 5.0, 5.0]
        slope, intercept, r_squared = _linear_regression(values)

        assert slope == 0.0
        assert intercept == 5.0


class TestAnomalyDetector:
    """Tests for AnomalyDetector class."""

    @pytest.fixture
    def detector(self):
        """Create anomaly detector with default settings."""
        return AnomalyDetector()

    def test_init_defaults(self):
        """Test default initialization."""
        detector = AnomalyDetector()
        assert detector.z_threshold == 3.0
        assert detector.trend_window == 10

    def test_init_custom(self):
        """Test custom initialization."""
        detector = AnomalyDetector(z_threshold=2.0, trend_window=20)
        assert detector.z_threshold == 2.0
        assert detector.trend_window == 20

    def test_detect_outlier_insufficient_data(self, detector):
        """Test outlier detection with insufficient historical data."""
        result = detector.detect_outlier(25.0, [])
        assert result.detected is False
        assert "Insufficient" in result.description

    def test_detect_outlier_normal_value(self, detector):
        """Test outlier detection with normal value."""
        historical = [24.0, 25.0, 26.0, 25.0, 24.0, 25.0]
        result = detector.detect_outlier(25.0, historical)
        assert result.detected is False

    def test_detect_outlier_anomaly(self, detector):
        """Test outlier detection with anomalous value."""
        historical = [24.0, 25.0, 26.0, 25.0, 24.0, 25.0]
        result = detector.detect_outlier(50.0, historical)  # Far from mean
        assert result.detected is True
        assert result.anomaly_type == AnomalyType.OUTLIER

    def test_detect_using_limits_in_control(self, detector):
        """Test limit-based detection for in-control value."""
        limits = ControlLimits(ucl=30.0, lcl=20.0, center_line=25.0)
        result = detector.detect_using_limits(
            value=25.0,
            limits=limits,
            sensor_id="temp-001",
            timestamp=datetime.now(timezone.utc),
        )
        assert result.detected is False

    def test_detect_using_limits_ucl_violation(self, detector):
        """Test limit-based detection for UCL violation."""
        limits = ControlLimits(ucl=30.0, lcl=20.0, center_line=25.0)
        result = detector.detect_using_limits(
            value=35.0,
            limits=limits,
            sensor_id="temp-001",
            timestamp=datetime.now(timezone.utc),
        )
        assert result.detected is True
        assert result.anomaly_type == AnomalyType.OUT_OF_CONTROL
        assert "exceeds UCL" in result.description

    def test_detect_using_limits_lcl_violation(self, detector):
        """Test limit-based detection for LCL violation."""
        limits = ControlLimits(ucl=30.0, lcl=20.0, center_line=25.0)
        result = detector.detect_using_limits(
            value=15.0,
            limits=limits,
            sensor_id="temp-001",
            timestamp=datetime.now(timezone.utc),
        )
        assert result.detected is True
        assert result.anomaly_type == AnomalyType.OUT_OF_CONTROL
        assert "below LCL" in result.description


class TestTrendAnalyzer:
    """Tests for TrendAnalyzer class."""

    @pytest.fixture
    def analyzer(self):
        """Create trend analyzer with default settings."""
        return TrendAnalyzer()

    def test_init_default(self):
        """Test default initialization."""
        analyzer = TrendAnalyzer()
        assert analyzer.min_points == 5

    def test_init_custom(self):
        """Test custom initialization."""
        analyzer = TrendAnalyzer(min_points=10)
        assert analyzer.min_points == 10

    def test_analyze_trend_insufficient_data(self, analyzer):
        """Test trend analysis with insufficient data."""
        result = analyzer.analyze_trend([1.0, 2.0])
        assert result.direction == TrendDirection.STABLE
        assert result.significant is False
        assert result.num_points == 2

    def test_analyze_trend_increasing(self, analyzer):
        """Test detection of increasing trend."""
        values = [1.0, 2.0, 3.0, 4.0, 5.0]
        result = analyzer.analyze_trend(values)

        assert result.direction == TrendDirection.INCREASING
        assert result.slope > 0
        assert result.r_squared == 1.0
        assert result.significant is True

    def test_analyze_trend_decreasing(self, analyzer):
        """Test detection of decreasing trend."""
        values = [5.0, 4.0, 3.0, 2.0, 1.0]
        result = analyzer.analyze_trend(values)

        assert result.direction == TrendDirection.DECREASING
        assert result.slope < 0
        assert result.significant is True

    def test_analyze_trend_stable(self, analyzer):
        """Test detection of stable (no) trend."""
        values = [5.0, 5.0, 5.0, 5.0, 5.0]
        result = analyzer.analyze_trend(values)

        assert result.direction == TrendDirection.STABLE
        assert abs(result.slope) < 0.001

    def test_detect_shift_insufficient_data(self, analyzer):
        """Test shift detection with insufficient data."""
        result = analyzer.detect_shift([25.0], baseline_mean=25.0)
        assert result is False

    def test_detect_shift_no_shift(self, analyzer):
        """Test shift detection when no shift present."""
        values = [25.0, 25.1, 24.9, 25.0, 25.1]
        result = analyzer.detect_shift(values, baseline_mean=25.0)
        assert result is False

    def test_detect_shift_present(self, analyzer):
        """Test shift detection when shift is present."""
        # Significant shift from baseline
        values = [25.0, 25.0, 30.0, 30.0, 30.0, 30.0]
        result = analyzer.detect_shift(values, baseline_mean=25.0)
        assert result is True

    def test_calculate_process_capability_insufficient_data(self, analyzer):
        """Test capability calculation with insufficient data."""
        result = analyzer.calculate_process_capability([25.0], usl=30.0, lsl=20.0)
        assert result["cp"] == 0.0
        assert result["cpk"] == 0.0
        assert result["capable"] is False

    def test_calculate_process_capability_no_variation(self, analyzer):
        """Test capability calculation with zero variation."""
        values = [25.0, 25.0, 25.0, 25.0, 25.0]
        result = analyzer.calculate_process_capability(values, usl=30.0, lsl=20.0)
        assert result["cp"] == float("inf")
        assert result["cpk"] == float("inf")
        assert result["capable"] is True

    def test_calculate_process_capability_capable(self, analyzer):
        """Test capability calculation for capable process."""
        # Small variation, well within spec limits
        values = [24.9, 25.0, 25.1, 25.0, 24.9, 25.0]
        result = analyzer.calculate_process_capability(values, usl=30.0, lsl=20.0)
        assert result["cp"] > 1.33
        assert result["cpk"] > 1.33
        assert result["capable"] is True

    def test_calculate_process_capability_not_capable(self, analyzer):
        """Test capability calculation for incapable process."""
        # Large variation relative to spec limits
        values = [15.0, 20.0, 25.0, 30.0, 35.0]
        result = analyzer.calculate_process_capability(values, usl=30.0, lsl=20.0)
        assert result["cpk"] < 1.33
        assert result["capable"] is False
