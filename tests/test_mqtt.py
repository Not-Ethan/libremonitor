"""Tests for MQTT client and sensor simulator modules."""

import json
from datetime import datetime, timezone, timedelta
from unittest.mock import MagicMock, patch

import pytest

from libremonitor.mqtt.client import (
    MQTTClient,
    MQTTConfig,
    parse_sensor_message,
    validate_reading_integrity,
)
from libremonitor.mqtt.simulator import (
    SensorSimulator,
    SimulatorConfig,
    SensorProfile,
    create_default_sensors,
)
from libremonitor.models.sensor import SensorType


class TestMQTTConfig:
    """Tests for MQTTConfig dataclass."""

    def test_default_config(self):
        """Test default configuration values."""
        config = MQTTConfig()
        assert config.broker_host == "localhost"
        assert config.broker_port == 1883
        assert config.client_id == "libremonitor"
        assert config.username is None
        assert config.password is None
        assert config.use_tls is False
        assert config.keepalive == 60

    def test_custom_config(self):
        """Test custom configuration values."""
        config = MQTTConfig(
            broker_host="mqtt.example.com",
            broker_port=8883,
            client_id="test-client",
            username="user",
            password="pass",
            use_tls=True,
            keepalive=120,
        )
        assert config.broker_host == "mqtt.example.com"
        assert config.broker_port == 8883
        assert config.client_id == "test-client"
        assert config.username == "user"
        assert config.password == "pass"
        assert config.use_tls is True
        assert config.keepalive == 120


class TestMQTTClient:
    """Tests for MQTTClient wrapper."""

    def test_client_initialization(self):
        """Test client initializes with config."""
        config = MQTTConfig(client_id="test-client")
        client = MQTTClient(config)
        assert client.is_connected is False

    @patch("libremonitor.mqtt.client.mqtt_client.Client")
    def test_client_with_credentials(self, mock_client_class):
        """Test client sets username/password when provided."""
        mock_instance = MagicMock()
        mock_client_class.return_value = mock_instance

        config = MQTTConfig(username="user", password="pass")
        MQTTClient(config)

        mock_instance.username_pw_set.assert_called_once_with("user", "pass")

    @patch("libremonitor.mqtt.client.mqtt_client.Client")
    def test_client_with_tls(self, mock_client_class):
        """Test client enables TLS when configured."""
        mock_instance = MagicMock()
        mock_client_class.return_value = mock_instance

        config = MQTTConfig(use_tls=True)
        MQTTClient(config)

        mock_instance.tls_set.assert_called_once()

    @patch("libremonitor.mqtt.client.mqtt_client.Client")
    def test_connect_success(self, mock_client_class):
        """Test successful connection."""
        mock_instance = MagicMock()
        mock_client_class.return_value = mock_instance

        config = MQTTConfig()
        client = MQTTClient(config)
        result = client.connect()

        assert result is True
        assert client.is_connected is True
        mock_instance.connect.assert_called_once_with("localhost", 1883, 60)

    @patch("libremonitor.mqtt.client.mqtt_client.Client")
    def test_connect_failure(self, mock_client_class):
        """Test connection failure."""
        mock_instance = MagicMock()
        mock_instance.connect.side_effect = Exception("Connection failed")
        mock_client_class.return_value = mock_instance

        config = MQTTConfig()
        client = MQTTClient(config)
        result = client.connect()

        assert result is False
        assert client.is_connected is False

    @patch("libremonitor.mqtt.client.mqtt_client.Client")
    def test_disconnect(self, mock_client_class):
        """Test disconnection."""
        mock_instance = MagicMock()
        mock_client_class.return_value = mock_instance

        config = MQTTConfig()
        client = MQTTClient(config)
        client.connect()
        client.disconnect()

        assert client.is_connected is False
        mock_instance.disconnect.assert_called_once()

    @patch("libremonitor.mqtt.client.mqtt_client.Client")
    def test_subscribe(self, mock_client_class):
        """Test topic subscription."""
        mock_instance = MagicMock()
        mock_client_class.return_value = mock_instance

        config = MQTTConfig()
        client = MQTTClient(config)
        client.subscribe("sensors/temperature")

        mock_instance.subscribe.assert_called_once_with("sensors/temperature")

    @patch("libremonitor.mqtt.client.mqtt_client.Client")
    def test_unsubscribe(self, mock_client_class):
        """Test topic unsubscription."""
        mock_instance = MagicMock()
        mock_client_class.return_value = mock_instance

        config = MQTTConfig()
        client = MQTTClient(config)
        client.unsubscribe("sensors/temperature")

        mock_instance.unsubscribe.assert_called_once_with("sensors/temperature")

    @patch("libremonitor.mqtt.client.mqtt_client.Client")
    def test_on_message_callback(self, mock_client_class):
        """Test message callback registration."""
        mock_instance = MagicMock()
        mock_client_class.return_value = mock_instance

        config = MQTTConfig()
        client = MQTTClient(config)

        callback = MagicMock()
        client.on_message(callback)

        # Verify callback is stored
        assert client._callback == callback

    @patch("libremonitor.mqtt.client.mqtt_client.Client")
    def test_start_stop_loop(self, mock_client_class):
        """Test network loop start/stop."""
        mock_instance = MagicMock()
        mock_client_class.return_value = mock_instance

        config = MQTTConfig()
        client = MQTTClient(config)

        client.start_loop()
        mock_instance.loop_start.assert_called_once()

        client.stop_loop()
        mock_instance.loop_stop.assert_called_once()


class TestParseSensorMessage:
    """Tests for parse_sensor_message function."""

    def test_parse_valid_message(self):
        """Test parsing valid JSON sensor message."""
        payload = json.dumps({
            "sensor_id": "temp-001",
            "timestamp": "2024-01-15T10:30:00Z",
            "value": 25.5,
            "checksum": "abc123",
        }).encode()

        reading = parse_sensor_message(payload)

        assert reading is not None
        assert reading.sensor_id == "temp-001"
        assert reading.value == 25.5
        assert reading.checksum == "abc123"

    def test_parse_message_without_checksum(self):
        """Test parsing message without optional checksum."""
        payload = json.dumps({
            "sensor_id": "temp-001",
            "timestamp": "2024-01-15T10:30:00Z",
            "value": 25.5,
        }).encode()

        reading = parse_sensor_message(payload)

        assert reading is not None
        assert reading.sensor_id == "temp-001"
        assert reading.checksum == ""

    def test_parse_invalid_json(self):
        """Test parsing invalid JSON returns None."""
        payload = b"not valid json"
        reading = parse_sensor_message(payload)
        assert reading is None

    def test_parse_missing_required_field(self):
        """Test parsing message with missing required field returns None."""
        payload = json.dumps({
            "sensor_id": "temp-001",
            "timestamp": "2024-01-15T10:30:00Z",
            # missing 'value'
        }).encode()

        reading = parse_sensor_message(payload)
        assert reading is None

    def test_parse_invalid_timestamp(self):
        """Test parsing message with invalid timestamp returns None."""
        payload = json.dumps({
            "sensor_id": "temp-001",
            "timestamp": "invalid-timestamp",
            "value": 25.5,
        }).encode()

        reading = parse_sensor_message(payload)
        assert reading is None


class TestSimulatorConfig:
    """Tests for SimulatorConfig dataclass."""

    def test_default_config(self):
        """Test default simulator configuration."""
        config = SimulatorConfig()
        assert config.broker_host == "localhost"
        assert config.broker_port == 1883
        assert config.publish_interval == 1.0
        assert config.num_sensors == 5


class TestSensorProfile:
    """Tests for SensorProfile dataclass."""

    def test_sensor_profile_defaults(self):
        """Test sensor profile with default values."""
        profile = SensorProfile(
            sensor_id="test-sensor",
            sensor_type=SensorType.TEMPERATURE,
            base_value=25.0,
        )
        assert profile.noise_stddev == 1.0
        assert profile.drift_rate == 0.0
        assert profile.min_value is None
        assert profile.max_value is None

    def test_sensor_profile_custom(self):
        """Test sensor profile with custom values."""
        profile = SensorProfile(
            sensor_id="test-sensor",
            sensor_type=SensorType.TEMPERATURE,
            base_value=25.0,
            noise_stddev=0.5,
            drift_rate=0.1,
            min_value=20.0,
            max_value=30.0,
        )
        assert profile.noise_stddev == 0.5
        assert profile.drift_rate == 0.1
        assert profile.min_value == 20.0
        assert profile.max_value == 30.0


class TestSensorSimulator:
    """Tests for SensorSimulator class."""

    @pytest.fixture
    def simulator(self):
        """Create simulator with test config."""
        config = SimulatorConfig()
        return SensorSimulator(config)

    @pytest.fixture
    def temp_profile(self):
        """Create temperature sensor profile."""
        return SensorProfile(
            sensor_id="temp-001",
            sensor_type=SensorType.TEMPERATURE,
            base_value=25.0,
            noise_stddev=0.5,
            min_value=20.0,
            max_value=30.0,
        )

    def test_add_sensor(self, simulator, temp_profile):
        """Test adding sensor to simulator."""
        simulator.add_sensor(temp_profile)
        assert "temp-001" in simulator._sensors

    def test_remove_sensor(self, simulator, temp_profile):
        """Test removing sensor from simulator."""
        simulator.add_sensor(temp_profile)
        simulator.remove_sensor("temp-001")
        assert "temp-001" not in simulator._sensors

    def test_remove_nonexistent_sensor(self, simulator):
        """Test removing nonexistent sensor does not raise."""
        simulator.remove_sensor("nonexistent")  # Should not raise

    def test_generate_reading(self, simulator, temp_profile):
        """Test generating single reading."""
        simulator.add_sensor(temp_profile)
        reading = simulator.generate_reading("temp-001")

        assert reading.sensor_id == "temp-001"
        assert 20.0 <= reading.value <= 30.0
        assert reading.checksum is not None

    def test_generate_reading_unknown_sensor(self, simulator):
        """Test generating reading for unknown sensor raises."""
        with pytest.raises(ValueError, match="Unknown sensor"):
            simulator.generate_reading("unknown")

    def test_generate_batch(self, simulator, temp_profile):
        """Test generating batch of readings."""
        simulator.add_sensor(temp_profile)
        readings = simulator.generate_batch("temp-001", count=10)

        assert len(readings) == 10
        for reading in readings:
            assert reading.sensor_id == "temp-001"
            assert 20.0 <= reading.value <= 30.0

    def test_generate_batch_with_interval(self, simulator, temp_profile):
        """Test batch generation with custom interval."""
        simulator.add_sensor(temp_profile)
        start = datetime(2024, 1, 15, 10, 0, 0, tzinfo=timezone.utc)
        interval = timedelta(minutes=5)

        readings = simulator.generate_batch(
            "temp-001",
            count=5,
            start_time=start,
            interval=interval,
        )

        assert len(readings) == 5
        for i, reading in enumerate(readings):
            expected_time = start + (i * interval)
            assert reading.timestamp == expected_time

    def test_start_stop(self, simulator):
        """Test start and stop simulation."""
        assert simulator.is_running is False

        simulator.start()
        assert simulator.is_running is True
        assert simulator._start_time is not None

        simulator.stop()
        assert simulator.is_running is False


class TestCreateDefaultSensors:
    """Tests for create_default_sensors function."""

    def test_creates_four_sensors(self):
        """Test that four default sensors are created."""
        sensors = create_default_sensors()
        assert len(sensors) == 4

    def test_sensor_types(self):
        """Test default sensor types."""
        sensors = create_default_sensors()
        types = {s.sensor_type for s in sensors}
        expected = {
            SensorType.TEMPERATURE,
            SensorType.HUMIDITY,
            SensorType.PRESSURE,
            SensorType.VIBRATION,
        }
        assert types == expected

    def test_sensor_ids(self):
        """Test default sensor IDs."""
        sensors = create_default_sensors()
        ids = {s.sensor_id for s in sensors}
        expected = {
            "temp-default",
            "humidity-default",
            "pressure-default",
            "vibration-default",
        }
        assert ids == expected
