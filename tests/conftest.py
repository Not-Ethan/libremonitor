"""Shared pytest fixtures for LibreMonitor tests."""

import pytest

from libremonitor.config import (
    DatabaseSettings,
    MQTTSettings,
    Settings,
    ValidationSettings,
    get_settings,
)


@pytest.fixture
def test_settings() -> Settings:
    """Provide test configuration settings.

    Returns settings configured for testing with debug mode enabled.
    """
    return Settings(
        database=DatabaseSettings(
            host="testhost",
            port=5433,
            name="testdb",
            user="testuser",
            password="testpass",
        ),
        mqtt=MQTTSettings(
            broker_host="testmqtt",
            broker_port=1884,
            client_id="test-client",
        ),
        validation=ValidationSettings(
            output_dir="test/validation",
            company_name="Test Company",
            system_name="Test System",
        ),
        debug=True,
        log_level="DEBUG",
    )


@pytest.fixture
def mock_database_settings() -> DatabaseSettings:
    """Provide mock database settings for testing."""
    return DatabaseSettings(
        host="mockhost",
        port=5432,
        name="mockdb",
        user="mockuser",
        password="mockpass",
    )


@pytest.fixture
def mock_mqtt_settings() -> MQTTSettings:
    """Provide mock MQTT settings for testing."""
    return MQTTSettings(
        broker_host="mockmqtt",
        broker_port=1883,
        client_id="mock-client",
        username="mockuser",
        password="mockpass",
    )


@pytest.fixture
def mock_validation_settings() -> ValidationSettings:
    """Provide mock validation settings for testing."""
    return ValidationSettings(
        output_dir="mock/validation",
        company_name="Mock Company",
        system_name="Mock System",
    )


@pytest.fixture(autouse=True)
def clear_settings_cache():
    """Clear settings cache before each test to ensure fresh settings."""
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
