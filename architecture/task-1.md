# Task 1: Project Setup and Configuration

## System Overview

Task 1 establishes the foundational project structure for LibreMonitor, a manufacturing line monitoring system for regulated medical device environments. This task creates the Python package skeleton, dependency management through pyproject.toml, and a Pydantic-based configuration system. The configuration module provides centralized settings management that all other system components will depend on for database connections, MQTT broker settings, and validation parameters.

## Files to Implement

### pyproject.toml

**Responsibilities:**
- Define project metadata (name, version, description)
- Specify all production and development dependencies
- Configure pytest, black, ruff, and mypy settings
- Define CLI entry point for libremonitor command

**Public Interface:**
```toml
[project]
name = "libremonitor"
version = "0.1.0"

[project.scripts]
libremonitor = "libremonitor.cli:main"
```

**Dependencies:**
- None (root configuration file)

**Example Usage:**
```bash
pip install -e ".[dev]"
libremonitor --help
```

### src/libremonitor/__init__.py

**Responsibilities:**
- Define package version
- Export key classes and functions for external use
- Initialize package namespace

**Public Interface:**
```python
__version__: str = "0.1.0"
```

**Dependencies:**
- None

**Example Usage:**
```python
from libremonitor import __version__
print(f"LibreMonitor v{__version__}")
```

### src/libremonitor/config.py

**Responsibilities:**
- Define Pydantic Settings model for configuration
- Load environment variables with validation
- Provide type-safe access to database, MQTT, and validation settings
- Support .env file loading

**Public Interface:**
```python
from pydantic_settings import BaseSettings
from typing import Optional

class DatabaseSettings(BaseSettings):
    """Database connection settings."""
    host: str = "localhost"
    port: int = 5432
    name: str = "libremonitor"
    user: str = "postgres"
    password: str = ""

    @property
    def connection_string(self) -> str:
        """Return SQLAlchemy connection string."""
        ...

class MQTTSettings(BaseSettings):
    """MQTT broker settings."""
    broker_host: str = "localhost"
    broker_port: int = 1883
    client_id: str = "libremonitor"
    username: Optional[str] = None
    password: Optional[str] = None

class ValidationSettings(BaseSettings):
    """Validation and compliance settings."""
    output_dir: str = "docs/validation"
    company_name: str = "LibreMonitor"
    system_name: str = "Manufacturing Monitor"

class Settings(BaseSettings):
    """Main application settings."""
    database: DatabaseSettings
    mqtt: MQTTSettings
    validation: ValidationSettings
    debug: bool = False
    log_level: str = "INFO"

    class Config:
        env_file = ".env"
        env_nested_delimiter = "__"

def get_settings() -> Settings:
    """Get application settings singleton."""
    ...
```

**Dependencies:**
- pydantic-settings (external package)
- python-dotenv (external package)

**Example Usage:**
```python
from libremonitor.config import get_settings

settings = get_settings()
print(f"Database: {settings.database.connection_string}")
print(f"MQTT Broker: {settings.mqtt.broker_host}:{settings.mqtt.broker_port}")
```

### .env.example

**Responsibilities:**
- Document all required and optional environment variables
- Provide sensible defaults for local development
- Guide users in creating their .env file

**Public Interface:**
```env
# Database Configuration
DATABASE__HOST=localhost
DATABASE__PORT=5432
DATABASE__NAME=libremonitor
DATABASE__USER=postgres
DATABASE__PASSWORD=

# MQTT Configuration
MQTT__BROKER_HOST=localhost
MQTT__BROKER_PORT=1883
MQTT__CLIENT_ID=libremonitor

# Validation Settings
VALIDATION__OUTPUT_DIR=docs/validation
VALIDATION__COMPANY_NAME=LibreMonitor
VALIDATION__SYSTEM_NAME=Manufacturing Monitor

# Application Settings
DEBUG=false
LOG_LEVEL=INFO
```

**Dependencies:**
- None

**Example Usage:**
```bash
cp .env.example .env
# Edit .env with actual values
```

### tests/__init__.py

**Responsibilities:**
- Mark tests directory as Python package
- Enable pytest discovery

**Public Interface:**
```python
# Empty file for package initialization
```

**Dependencies:**
- None

### tests/conftest.py

**Responsibilities:**
- Define shared pytest fixtures
- Provide test configuration settings
- Set up test database configuration
- Create reusable mock objects

**Public Interface:**
```python
import pytest
from libremonitor.config import Settings, DatabaseSettings, MQTTSettings, ValidationSettings

@pytest.fixture
def test_settings() -> Settings:
    """Provide test configuration settings."""
    ...

@pytest.fixture
def mock_database_settings() -> DatabaseSettings:
    """Provide mock database settings for testing."""
    ...

@pytest.fixture
def mock_mqtt_settings() -> MQTTSettings:
    """Provide mock MQTT settings for testing."""
    ...
```

**Dependencies:**
- pytest
- libremonitor.config

**Example Usage:**
```python
def test_something(test_settings):
    assert test_settings.debug == True
```

## Dependency Contracts (Read-Only)

This task has no dependencies on other tasks. It is the foundation that other tasks build upon.

## Test Expectations

### Unit Tests

Tests should verify:
- [ ] `test_database_settings_defaults`: DatabaseSettings creates with expected defaults (host="localhost", port=5432)
- [ ] `test_database_connection_string`: DatabaseSettings.connection_string returns valid PostgreSQL URI format "postgresql://user:pass@host:port/name"
- [ ] `test_mqtt_settings_defaults`: MQTTSettings creates with expected defaults (broker_host="localhost", broker_port=1883)
- [ ] `test_validation_settings_defaults`: ValidationSettings creates with expected defaults (output_dir="docs/validation")
- [ ] `test_settings_loads_from_env`: Settings loads values from environment variables correctly
- [ ] `test_settings_nested_delimiter`: Settings supports "__" delimiter for nested config (DATABASE__HOST)
- [ ] `test_get_settings_returns_singleton`: get_settings() returns consistent Settings instance
- [ ] `test_settings_debug_mode`: Settings.debug correctly parses boolean from environment

### Test Data Requirements
- Mock environment variables for testing config loading
- Use pytest monkeypatch to set environment variables

### Mocking Requirements
- Environment variables should be mocked using pytest's monkeypatch fixture
- No external services need to be mocked for this task
