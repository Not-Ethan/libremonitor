"""Configuration management for LibreMonitor using Pydantic Settings."""

from functools import lru_cache
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class DatabaseSettings(BaseSettings):
    """Database connection settings."""

    model_config = SettingsConfigDict(
        env_prefix="DATABASE__",
        env_file=".env",
        extra="ignore",
    )

    host: str = "localhost"
    port: int = 5432
    name: str = "libremonitor"
    user: str = "postgres"
    password: str = ""

    @property
    def connection_string(self) -> str:
        """Return SQLAlchemy connection string."""
        return f"postgresql://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"


class MQTTSettings(BaseSettings):
    """MQTT broker settings."""

    model_config = SettingsConfigDict(
        env_prefix="MQTT__",
        env_file=".env",
        extra="ignore",
    )

    broker_host: str = "localhost"
    broker_port: int = 1883
    client_id: str = "libremonitor"
    username: Optional[str] = None
    password: Optional[str] = None


class ValidationSettings(BaseSettings):
    """Validation and compliance settings."""

    model_config = SettingsConfigDict(
        env_prefix="VALIDATION__",
        env_file=".env",
        extra="ignore",
    )

    output_dir: str = "docs/validation"
    company_name: str = "LibreMonitor"
    system_name: str = "Manufacturing Monitor"


class Settings(BaseSettings):
    """Main application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_nested_delimiter="__",
        extra="ignore",
    )

    database: DatabaseSettings = Field(default_factory=DatabaseSettings)
    mqtt: MQTTSettings = Field(default_factory=MQTTSettings)
    validation: ValidationSettings = Field(default_factory=ValidationSettings)
    debug: bool = False
    log_level: str = "INFO"


@lru_cache()
def get_settings() -> Settings:
    """Get application settings singleton.

    Uses lru_cache to ensure the same Settings instance is returned
    on subsequent calls.

    Returns:
        Settings: The application settings instance.
    """
    return Settings()
