# Task 3: MQTT Client and Sensor Simulator

## System Overview

Task 3 implements the IoT data ingestion layer for LibreMonitor, providing an MQTT client wrapper for real-time sensor data collection and a sensor data simulator for testing and demonstration. The MQTT client subscribes to sensor topics, validates incoming data integrity using checksums, and persists readings to the database. The simulator generates realistic sensor readings for temperature, humidity, pressure, and vibration with configurable noise and drift patterns. This enables Industry 4.0 manufacturing monitoring without requiring physical sensor hardware.

## Files to Implement

### src/libremonitor/mqtt/__init__.py

**Responsibilities:**
- Export MQTT client and simulator classes
- Provide convenient imports for external use

**Public Interface:**
```python
from libremonitor.mqtt.client import MQTTClient, MQTTConfig
from libremonitor.mqtt.simulator import SensorSimulator, SimulatorConfig

__all__ = [
    "MQTTClient",
    "MQTTConfig",
    "SensorSimulator",
    "SimulatorConfig",
]
```

**Dependencies:**
- libremonitor.mqtt.client
- libremonitor.mqtt.simulator

### src/libremonitor/mqtt/client.py

**Responsibilities:**
- Wrap paho-mqtt client for sensor data ingestion
- Subscribe to sensor data topics
- Validate incoming data with checksum verification
- Persist validated readings to database
- Handle connection errors and reconnection
- Support TLS/SSL for secure connections

**Public Interface:**
```python
from paho.mqtt import client as mqtt_client
from dataclasses import dataclass
from typing import Callable, Optional
from libremonitor.models.sensor import SensorReading

@dataclass
class MQTTConfig:
    """MQTT client configuration."""
    broker_host: str = "localhost"
    broker_port: int = 1883
    client_id: str = "libremonitor"
    username: Optional[str] = None
    password: Optional[str] = None
    use_tls: bool = False
    keepalive: int = 60

class MQTTClient:
    """MQTT client for sensor data ingestion."""

    def __init__(self, config: MQTTConfig) -> None:
        """Initialize MQTT client with configuration."""
        ...

    def connect(self) -> bool:
        """Connect to MQTT broker. Returns True on success."""
        ...

    def disconnect(self) -> None:
        """Disconnect from MQTT broker."""
        ...

    def subscribe(self, topic: str) -> None:
        """Subscribe to a topic for sensor data."""
        ...

    def unsubscribe(self, topic: str) -> None:
        """Unsubscribe from a topic."""
        ...

    def on_message(self, callback: Callable[[str, bytes], None]) -> None:
        """Set callback for incoming messages."""
        ...

    def start_loop(self) -> None:
        """Start the network loop in background thread."""
        ...

    def stop_loop(self) -> None:
        """Stop the network loop."""
        ...

    @property
    def is_connected(self) -> bool:
        """Check if client is connected to broker."""
        ...

def parse_sensor_message(payload: bytes) -> Optional[SensorReading]:
    """Parse MQTT message payload into SensorReading.

    Expected payload format (JSON):
    {
        "sensor_id": "temp-001",
        "timestamp": "2024-01-15T10:30:00Z",
        "value": 25.5,
        "checksum": "abc123..."
    }
    """
    ...

def validate_reading_integrity(reading: SensorReading) -> bool:
    """Validate reading data integrity using checksum."""
    ...
```

**Dependencies:**
- paho-mqtt (external package)
- libremonitor.models.sensor (SensorReading)
- libremonitor.database (session management)
- libremonitor.config (MQTTSettings)

**Example Usage:**
```python
from libremonitor.mqtt import MQTTClient, MQTTConfig
from libremonitor.database import get_session, SensorQueries

config = MQTTConfig(broker_host="localhost", broker_port=1883)
client = MQTTClient(config)

def handle_reading(topic: str, payload: bytes):
    reading = parse_sensor_message(payload)
    if reading and validate_reading_integrity(reading):
        with get_session() as session:
            SensorQueries.insert_reading(session, reading)

client.on_message(handle_reading)
client.connect()
client.subscribe("sensors/+/readings")
client.start_loop()
```

### src/libremonitor/mqtt/simulator.py

**Responsibilities:**
- Generate simulated sensor readings for testing
- Support multiple sensor types (temperature, humidity, pressure, vibration)
- Configurable base values, noise levels, and drift
- Publish readings to MQTT broker
- Support batch generation for testing

**Public Interface:**
```python
from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime, timedelta
from libremonitor.models.sensor import SensorType, SensorReading, Sensor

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
        ...

    def add_sensor(self, profile: SensorProfile) -> None:
        """Add a sensor to the simulation."""
        ...

    def remove_sensor(self, sensor_id: str) -> None:
        """Remove a sensor from the simulation."""
        ...

    def generate_reading(self, sensor_id: str) -> SensorReading:
        """Generate a single reading for a sensor."""
        ...

    def generate_batch(
        self,
        sensor_id: str,
        count: int,
        start_time: Optional[datetime] = None,
        interval: timedelta = timedelta(seconds=1)
    ) -> List[SensorReading]:
        """Generate a batch of readings for testing."""
        ...

    def start(self) -> None:
        """Start publishing simulated readings to MQTT."""
        ...

    def stop(self) -> None:
        """Stop the simulation."""
        ...

    @property
    def is_running(self) -> bool:
        """Check if simulator is running."""
        ...

def create_default_sensors() -> List[SensorProfile]:
    """Create default sensor profiles for common manufacturing monitoring.

    Returns profiles for:
    - Temperature sensor (20-30°C, typical cleanroom)
    - Humidity sensor (40-60%, typical cleanroom)
    - Pressure sensor (101-103 kPa, slight positive pressure)
    - Vibration sensor (0-10 mm/s, machine vibration)
    """
    ...
```

**Dependencies:**
- paho-mqtt (external package)
- libremonitor.models.sensor (SensorType, SensorReading, Sensor)
- numpy or random (for noise generation)

**Example Usage:**
```python
from libremonitor.mqtt import SensorSimulator, SimulatorConfig, SensorProfile
from libremonitor.models.sensor import SensorType

config = SimulatorConfig(num_sensors=3, publish_interval=2.0)
simulator = SensorSimulator(config)

# Add custom sensor
simulator.add_sensor(SensorProfile(
    sensor_id="temp-custom",
    sensor_type=SensorType.TEMPERATURE,
    base_value=25.0,
    noise_stddev=0.5
))

# Generate test data
readings = simulator.generate_batch("temp-custom", count=100)

# Or run continuous simulation
simulator.start()
# ... later
simulator.stop()
```

## Dependency Contracts (Read-Only)

These interfaces are imported but NOT implemented by this task:

### From task-1: src/libremonitor/config.py

```python
class MQTTSettings(BaseSettings):
    broker_host: str
    broker_port: int
    client_id: str
    username: Optional[str]
    password: Optional[str]

def get_settings() -> Settings: ...
```

### From task-2: src/libremonitor/models/sensor.py

```python
class SensorType(PyEnum):
    TEMPERATURE = "temperature"
    HUMIDITY = "humidity"
    PRESSURE = "pressure"
    VIBRATION = "vibration"

class Sensor(Base):
    id: Mapped[str]
    name: Mapped[str]
    sensor_type: Mapped[SensorType]
    location: Mapped[str]
    unit: Mapped[str]

class SensorReading(Base):
    id: Mapped[int]
    sensor_id: Mapped[str]
    timestamp: Mapped[datetime]
    value: Mapped[float]
    checksum: Mapped[str]

    def compute_checksum(self) -> str: ...
    def verify_integrity(self) -> bool: ...
```

### From task-2: src/libremonitor/database/queries.py

```python
class SensorQueries:
    @staticmethod
    def insert_reading(session: Session, reading: SensorReading) -> SensorReading: ...
```

### From task-2: src/libremonitor/database/connection.py

```python
@contextmanager
def get_session() -> Generator[Session, None, None]: ...
```

## Test Expectations

### Unit Tests

Tests should verify:
- [ ] `test_mqtt_config_defaults`: MQTTConfig creates with expected defaults (host="localhost", port=1883)
- [ ] `test_mqtt_client_init`: MQTTClient initializes with MQTTConfig without errors
- [ ] `test_mqtt_client_connect_success`: MQTTClient.connect() returns True when broker available (mocked)
- [ ] `test_mqtt_client_connect_failure`: MQTTClient.connect() returns False when broker unavailable (mocked)
- [ ] `test_mqtt_client_subscribe`: MQTTClient.subscribe() adds topic subscription
- [ ] `test_mqtt_client_on_message_callback`: on_message callback receives topic and payload
- [ ] `test_parse_sensor_message_valid`: parse_sensor_message() returns SensorReading for valid JSON
- [ ] `test_parse_sensor_message_invalid`: parse_sensor_message() returns None for invalid JSON
- [ ] `test_parse_sensor_message_missing_fields`: parse_sensor_message() returns None when required fields missing
- [ ] `test_validate_reading_integrity_valid`: validate_reading_integrity() returns True for valid checksum
- [ ] `test_validate_reading_integrity_tampered`: validate_reading_integrity() returns False for tampered data
- [ ] `test_simulator_config_defaults`: SimulatorConfig creates with expected defaults
- [ ] `test_sensor_profile_creation`: SensorProfile creates with required fields
- [ ] `test_simulator_add_sensor`: SensorSimulator.add_sensor() registers sensor profile
- [ ] `test_simulator_generate_reading`: generate_reading() returns SensorReading with valid data
- [ ] `test_simulator_reading_has_checksum`: Generated reading has non-empty checksum
- [ ] `test_simulator_reading_value_in_range`: Generated value respects min_value/max_value bounds
- [ ] `test_simulator_generate_batch`: generate_batch() returns list of correct length
- [ ] `test_simulator_batch_timestamps`: Batch readings have incrementing timestamps
- [ ] `test_create_default_sensors`: create_default_sensors() returns 4 profiles (temp, humidity, pressure, vibration)
- [ ] `test_temperature_profile_values`: Temperature profile has base_value ~25, reasonable noise

### Test Data Requirements
- Mock MQTT broker responses
- Valid sensor message JSON: `{"sensor_id": "temp-001", "timestamp": "2024-01-15T10:30:00Z", "value": 25.5, "checksum": "..."}`
- Invalid JSON payloads for error testing
- SensorProfile configurations for each SensorType

### Mocking Requirements
- paho-mqtt client should be mocked for unit tests
- MQTT broker connection should be mocked (not actual network calls)
- Database session should be mocked for message handling tests
- Use fixed random seed for deterministic simulator tests
