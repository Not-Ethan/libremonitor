"""Sensor data simulator for testing and demonstration."""

import random
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional

from libremonitor.models.sensor import SensorReading, SensorType


@dataclass
class SimulatorConfig:
    """Sensor simulator configuration."""
    broker_host: str = "localhost"
    broker_port: int = 1883
    publish_interval: float = 1.0  # seconds
    num_sensors: int = 5


@dataclass
class SensorProfile:
    """Configuration for a simulated sensor."""
    sensor_id: str
    sensor_type: SensorType
    base_value: float
    noise_stddev: float = 1.0
    drift_rate: float = 0.0  # units per hour
    min_value: Optional[float] = None
    max_value: Optional[float] = None


class SensorSimulator:
    """Simulates sensor data for testing."""

    def __init__(self, config: SimulatorConfig) -> None:
        """Initialize simulator with configuration."""
        self._config = config
        self._sensors: Dict[str, SensorProfile] = {}
        self._running = False
        self._start_time: Optional[datetime] = None

    def add_sensor(self, profile: SensorProfile) -> None:
        """Add a sensor to the simulation."""
        self._sensors[profile.sensor_id] = profile

    def remove_sensor(self, sensor_id: str) -> None:
        """Remove a sensor from the simulation."""
        if sensor_id in self._sensors:
            del self._sensors[sensor_id]

    def generate_reading(self, sensor_id: str) -> SensorReading:
        """Generate a single reading for a sensor."""
        if sensor_id not in self._sensors:
            raise ValueError(f"Unknown sensor: {sensor_id}")

        profile = self._sensors[sensor_id]
        timestamp = datetime.now(timezone.utc)

        # Calculate base value with drift
        drift = 0.0
        if self._start_time and profile.drift_rate != 0:
            elapsed_hours = (timestamp - self._start_time).total_seconds() / 3600
            drift = elapsed_hours * profile.drift_rate

        # Add noise using gaussian distribution
        noise = random.gauss(0, profile.noise_stddev)
        value = profile.base_value + drift + noise

        # Apply min/max constraints
        if profile.min_value is not None:
            value = max(profile.min_value, value)
        if profile.max_value is not None:
            value = min(profile.max_value, value)

        reading = SensorReading(
            sensor_id=sensor_id,
            timestamp=timestamp,
            value=value,
        )
        reading.checksum = reading.compute_checksum()

        return reading

    def generate_batch(
        self,
        sensor_id: str,
        count: int,
        start_time: Optional[datetime] = None,
        interval: timedelta = timedelta(seconds=1),
    ) -> List[SensorReading]:
        """Generate a batch of readings for testing."""
        if sensor_id not in self._sensors:
            raise ValueError(f"Unknown sensor: {sensor_id}")

        profile = self._sensors[sensor_id]
        readings: List[SensorReading] = []

        if start_time is None:
            start_time = datetime.now(timezone.utc)

        for i in range(count):
            timestamp = start_time + (i * interval)

            # Calculate drift
            drift = 0.0
            if profile.drift_rate != 0:
                elapsed_hours = (i * interval).total_seconds() / 3600
                drift = elapsed_hours * profile.drift_rate

            # Add noise
            noise = random.gauss(0, profile.noise_stddev)
            value = profile.base_value + drift + noise

            # Apply constraints
            if profile.min_value is not None:
                value = max(profile.min_value, value)
            if profile.max_value is not None:
                value = min(profile.max_value, value)

            reading = SensorReading(
                sensor_id=sensor_id,
                timestamp=timestamp,
                value=value,
            )
            reading.checksum = reading.compute_checksum()
            readings.append(reading)

        return readings

    def start(self) -> None:
        """Start publishing simulated readings to MQTT."""
        self._running = True
        self._start_time = datetime.now(timezone.utc)

    def stop(self) -> None:
        """Stop the simulation."""
        self._running = False

    @property
    def is_running(self) -> bool:
        """Check if simulator is running."""
        return self._running


def create_default_sensors() -> List[SensorProfile]:
    """Create default sensor profiles for common manufacturing monitoring.

    Returns profiles for:
    - Temperature sensor (20-30C, typical cleanroom)
    - Humidity sensor (40-60%, typical cleanroom)
    - Pressure sensor (101-103 kPa, slight positive pressure)
    - Vibration sensor (0-10 mm/s, machine vibration)
    """
    return [
        SensorProfile(
            sensor_id="temp-default",
            sensor_type=SensorType.TEMPERATURE,
            base_value=25.0,
            noise_stddev=0.5,
            min_value=20.0,
            max_value=30.0,
        ),
        SensorProfile(
            sensor_id="humidity-default",
            sensor_type=SensorType.HUMIDITY,
            base_value=50.0,
            noise_stddev=2.0,
            min_value=40.0,
            max_value=60.0,
        ),
        SensorProfile(
            sensor_id="pressure-default",
            sensor_type=SensorType.PRESSURE,
            base_value=102.0,
            noise_stddev=0.2,
            min_value=101.0,
            max_value=103.0,
        ),
        SensorProfile(
            sensor_id="vibration-default",
            sensor_type=SensorType.VIBRATION,
            base_value=2.0,
            noise_stddev=1.0,
            min_value=0.0,
            max_value=10.0,
        ),
    ]
