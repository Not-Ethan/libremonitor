"""Database query functions for LibreMonitor."""

from datetime import datetime
from typing import List, Optional

from sqlalchemy.orm import Session

from libremonitor.models.sensor import Sensor, SensorReading
from libremonitor.models.validation import ValidationRecord, ValidationType
from libremonitor.models.audit import AuditEntry, AuditAction


class SensorQueries:
    """Query functions for sensor data."""

    @staticmethod
    def get_all_sensors(session: Session) -> List[Sensor]:
        """Get all registered sensors."""
        return session.query(Sensor).all()

    @staticmethod
    def get_sensor_by_id(session: Session, sensor_id: str) -> Optional[Sensor]:
        """Get sensor by ID."""
        return session.query(Sensor).filter(Sensor.id == sensor_id).first()

    @staticmethod
    def create_sensor(session: Session, sensor: Sensor) -> Sensor:
        """Create a new sensor."""
        session.add(sensor)
        session.flush()
        return sensor

    @staticmethod
    def get_readings_by_time_range(
        session: Session,
        sensor_id: str,
        start_time: datetime,
        end_time: datetime
    ) -> List[SensorReading]:
        """Get sensor readings within time range."""
        return session.query(SensorReading).filter(
            SensorReading.sensor_id == sensor_id,
            SensorReading.timestamp >= start_time,
            SensorReading.timestamp <= end_time
        ).all()

    @staticmethod
    def insert_reading(session: Session, reading: SensorReading) -> SensorReading:
        """Insert a new sensor reading."""
        session.add(reading)
        session.flush()
        return reading


class ValidationQueries:
    """Query functions for validation records."""

    @staticmethod
    def create_validation_record(
        session: Session,
        record: ValidationRecord
    ) -> ValidationRecord:
        """Create a new validation record."""
        session.add(record)
        session.flush()
        return record

    @staticmethod
    def get_validation_by_type(
        session: Session,
        validation_type: str
    ) -> List[ValidationRecord]:
        """Get validation records by type (IQ/OQ/PQ)."""
        # Convert string to enum for comparison
        try:
            vtype = ValidationType(validation_type)
        except ValueError:
            return []
        return session.query(ValidationRecord).filter(
            ValidationRecord.validation_type == vtype
        ).all()

    @staticmethod
    def get_latest_validation(
        session: Session,
        validation_type: str
    ) -> Optional[ValidationRecord]:
        """Get most recent validation record by type."""
        # Convert string to enum for comparison
        try:
            vtype = ValidationType(validation_type)
        except ValueError:
            return None
        return session.query(ValidationRecord).filter(
            ValidationRecord.validation_type == vtype
        ).order_by(ValidationRecord.created_at.desc()).first()


class AuditQueries:
    """Query functions for audit trail."""

    @staticmethod
    def create_audit_entry(session: Session, entry: AuditEntry) -> AuditEntry:
        """Create a new audit trail entry."""
        session.add(entry)
        session.flush()
        return entry

    @staticmethod
    def get_audit_entries_by_time_range(
        session: Session,
        start_time: datetime,
        end_time: datetime
    ) -> List[AuditEntry]:
        """Get audit entries within time range."""
        return session.query(AuditEntry).filter(
            AuditEntry.timestamp >= start_time,
            AuditEntry.timestamp <= end_time
        ).all()

    @staticmethod
    def get_audit_entries_by_action(
        session: Session,
        action: str
    ) -> List[AuditEntry]:
        """Get audit entries by action type."""
        # Convert string to enum for comparison
        try:
            act = AuditAction(action)
        except ValueError:
            return []
        return session.query(AuditEntry).filter(
            AuditEntry.action == act
        ).all()
