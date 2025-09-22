"""Sensor models for IoT data."""

import hashlib
from datetime import datetime
from enum import Enum as PyEnum
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    pass

from libremonitor.models import Base


class SensorType(PyEnum):
    """Sensor type enumeration."""
    TEMPERATURE = "temperature"
    HUMIDITY = "humidity"
    PRESSURE = "pressure"
    VIBRATION = "vibration"


class Sensor(Base):
    """Sensor registration model."""
    __tablename__ = "sensors"

    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    sensor_type: Mapped[SensorType] = mapped_column(Enum(SensorType))
    location: Mapped[str] = mapped_column(String(100))
    unit: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    readings: Mapped[List["SensorReading"]] = relationship(back_populates="sensor")


class SensorReading(Base):
    """Sensor reading time-series model."""
    __tablename__ = "sensor_readings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    sensor_id: Mapped[str] = mapped_column(ForeignKey("sensors.id"))
    timestamp: Mapped[datetime] = mapped_column(DateTime, index=True)
    value: Mapped[float] = mapped_column(Float)
    checksum: Mapped[str] = mapped_column(String(64))  # SHA-256 for integrity

    sensor: Mapped["Sensor"] = relationship(back_populates="readings")

    def compute_checksum(self) -> str:
        """Compute SHA-256 checksum for data integrity."""
        data = f"{self.sensor_id}|{self.timestamp.isoformat()}|{self.value}"
        return hashlib.sha256(data.encode()).hexdigest()

    def verify_integrity(self) -> bool:
        """Verify reading integrity against stored checksum."""
        return self.checksum == self.compute_checksum()
