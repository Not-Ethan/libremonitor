"""MQTT client wrapper for sensor data ingestion."""

import json
from dataclasses import dataclass
from typing import Callable, Optional

from paho.mqtt import client as mqtt_client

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
        self._config = config
        self._client = mqtt_client.Client(
            callback_api_version=mqtt_client.CallbackAPIVersion.VERSION2,
            client_id=config.client_id,
        )
        self._callback: Optional[Callable[[str, bytes], None]] = None
        self._connected = False

        if config.username and config.password:
            self._client.username_pw_set(config.username, config.password)

        if config.use_tls:
            self._client.tls_set()

    def connect(self) -> bool:
        """Connect to MQTT broker. Returns True on success."""
        try:
            self._client.connect(
                self._config.broker_host,
                self._config.broker_port,
                self._config.keepalive,
            )
            self._connected = True
            return True
        except Exception:
            self._connected = False
            return False

    def disconnect(self) -> None:
        """Disconnect from MQTT broker."""
        self._client.disconnect()
        self._connected = False

    def subscribe(self, topic: str) -> None:
        """Subscribe to a topic for sensor data."""
        self._client.subscribe(topic)

    def unsubscribe(self, topic: str) -> None:
        """Unsubscribe from a topic."""
        self._client.unsubscribe(topic)

    def on_message(self, callback: Callable[[str, bytes], None]) -> None:
        """Set callback for incoming messages."""
        self._callback = callback
        self._client.on_message = self._handle_message

    def _handle_message(
        self, client: mqtt_client.Client, userdata: object, msg: mqtt_client.MQTTMessage
    ) -> None:
        """Internal message handler that invokes user callback."""
        if self._callback:
            self._callback(msg.topic, msg.payload)

    def start_loop(self) -> None:
        """Start the network loop in background thread."""
        self._client.loop_start()

    def stop_loop(self) -> None:
        """Stop the network loop."""
        self._client.loop_stop()

    @property
    def is_connected(self) -> bool:
        """Check if client is connected to broker."""
        return self._connected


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
    try:
        data = json.loads(payload.decode())

        required_fields = ["sensor_id", "timestamp", "value"]
        for field in required_fields:
            if field not in data:
                return None

        from datetime import datetime

        timestamp_str = data["timestamp"]
        if timestamp_str.endswith("Z"):
            timestamp_str = timestamp_str[:-1] + "+00:00"
        timestamp = datetime.fromisoformat(timestamp_str)

        return SensorReading(
            sensor_id=data["sensor_id"],
            timestamp=timestamp,
            value=float(data["value"]),
            checksum=data.get("checksum", ""),
        )
    except (json.JSONDecodeError, ValueError, KeyError):
        return None


def validate_reading_integrity(reading: SensorReading) -> bool:
    """Validate reading data integrity using checksum."""
    return reading.verify_integrity()
