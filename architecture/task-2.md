# Task 2: Database Layer and Models

## System Overview

Task 2 implements the data persistence layer for LibreMonitor, providing SQLAlchemy models for sensors, validation records, and audit trails. This task establishes the database connection management with connection pooling, SQL query functions for CRUD operations, and TimescaleDB hypertable configuration for efficient time-series data storage. All database operations support full audit traceability as required in regulated manufacturing environments.

## Files to Implement

### src/libremonitor/database/__init__.py

**Responsibilities:**
- Export database connection and session management
- Export model classes for external use

**Public Interface:**
```python
from libremonitor.database.connection import (
    get_engine,
    get_session,
    init_db,
    DatabaseSession,
)
from libremonitor.database.queries import SensorQueries, ValidationQueries, AuditQueries

__all__ = [
    "get_engine",
    "get_session",
    "init_db",
    "DatabaseSession",
    "SensorQueries",
    "ValidationQueries",
    "AuditQueries",
]
```

**Dependencies:**
- libremonitor.database.connection
- libremonitor.database.queries

### src/libremonitor/database/connection.py

**Responsibilities:**
- Create and manage SQLAlchemy engine with connection pooling
- Provide session factory and context manager
- Initialize database schema (create tables)
- Configure TimescaleDB hypertables for time-series data

**Public Interface:**
```python
from sqlalchemy import Engine
from sqlalchemy.orm import Session
from contextlib import contextmanager
from typing import Generator

def get_engine() -> Engine:
    """Get SQLAlchemy engine with connection pooling."""
    ...

@contextmanager
def get_session() -> Generator[Session, None, None]:
    """Get database session context manager."""
    ...

def init_db() -> None:
    """Initialize database schema and TimescaleDB hypertables."""
    ...

class DatabaseSession:
    """Database session context manager class."""

    def __enter__(self) -> Session:
        ...

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        ...
```

**Dependencies:**
- sqlalchemy
- libremonitor.config (Settings)
- libremonitor.models (all model classes)

**Example Usage:**
```python
from libremonitor.database import get_session, init_db

# Initialize database
init_db()

# Use session
with get_session() as session:
    sensors = session.query(Sensor).all()
```

### src/libremonitor/database/queries.py

**Responsibilities:**
- Implement query functions for sensor data CRUD
- Implement query functions for validation records
- Implement query functions for audit trail entries
- Provide time-range queries optimized for TimescaleDB

**Public Interface:**
```python
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from libremonitor.models.sensor import SensorReading, Sensor
from libremonitor.models.validation import ValidationRecord
from libremonitor.models.audit import AuditEntry

class SensorQueries:
    """Query functions for sensor data."""

    @staticmethod
    def get_all_sensors(session: Session) -> List[Sensor]:
        """Get all registered sensors."""
        ...

    @staticmethod
    def get_sensor_by_id(session: Session, sensor_id: str) -> Optional[Sensor]:
        """Get sensor by ID."""
        ...

    @staticmethod
    def create_sensor(session: Session, sensor: Sensor) -> Sensor:
        """Create a new sensor."""
        ...

    @staticmethod
    def get_readings_by_time_range(
        session: Session,
        sensor_id: str,
        start_time: datetime,
        end_time: datetime
    ) -> List[SensorReading]:
        """Get sensor readings within time range."""
        ...

    @staticmethod
    def insert_reading(session: Session, reading: SensorReading) -> SensorReading:
        """Insert a new sensor reading."""
        ...

class ValidationQueries:
    """Query functions for validation records."""

    @staticmethod
    def create_validation_record(
        session: Session,
        record: ValidationRecord
    ) -> ValidationRecord:
        """Create a new validation record."""
        ...

    @staticmethod
    def get_validation_by_type(
        session: Session,
        validation_type: str
    ) -> List[ValidationRecord]:
        """Get validation records by type (IQ/OQ/PQ)."""
        ...

    @staticmethod
    def get_latest_validation(
        session: Session,
        validation_type: str
    ) -> Optional[ValidationRecord]:
        """Get most recent validation record by type."""
        ...

class AuditQueries:
    """Query functions for audit trail."""

    @staticmethod
    def create_audit_entry(session: Session, entry: AuditEntry) -> AuditEntry:
        """Create a new audit trail entry."""
        ...

    @staticmethod
    def get_audit_entries_by_time_range(
        session: Session,
        start_time: datetime,
        end_time: datetime
    ) -> List[AuditEntry]:
        """Get audit entries within time range."""
        ...

    @staticmethod
    def get_audit_entries_by_action(
        session: Session,
        action: str
    ) -> List[AuditEntry]:
        """Get audit entries by action type."""
        ...
```

**Dependencies:**
- sqlalchemy.orm
- libremonitor.models.sensor
- libremonitor.models.validation
- libremonitor.models.audit

**Example Usage:**
```python
from libremonitor.database import get_session, SensorQueries
from datetime import datetime, timedelta

with get_session() as session:
    readings = SensorQueries.get_readings_by_time_range(
        session,
        sensor_id="temp-001",
        start_time=datetime.now() - timedelta(hours=1),
        end_time=datetime.now()
    )
```

### src/libremonitor/models/__init__.py

**Responsibilities:**
- Export all model classes
- Define SQLAlchemy declarative base

**Public Interface:**
```python
from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    """SQLAlchemy declarative base for all models."""
    pass

from libremonitor.models.sensor import Sensor, SensorReading, SensorType
from libremonitor.models.validation import ValidationRecord, ValidationType
from libremonitor.models.audit import AuditEntry, AuditAction

__all__ = [
    "Base",
    "Sensor",
    "SensorReading",
    "SensorType",
    "ValidationRecord",
    "ValidationType",
    "AuditEntry",
    "AuditAction",
]
```

**Dependencies:**
- sqlalchemy.orm
- All model submodules

### src/libremonitor/models/sensor.py

**Responsibilities:**
- Define Sensor SQLAlchemy model
- Define SensorReading model for time-series data
- Define SensorType enum for sensor categories
- Include data integrity fields (checksum)

**Public Interface:**
```python
from sqlalchemy import Column, String, Float, DateTime, Enum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from enum import Enum as PyEnum
from typing import Optional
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

    readings: Mapped[list["SensorReading"]] = relationship(back_populates="sensor")

class SensorReading(Base):
    """Sensor reading time-series model."""
    __tablename__ = "sensor_readings"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    sensor_id: Mapped[str] = mapped_column(ForeignKey("sensors.id"))
    timestamp: Mapped[datetime] = mapped_column(DateTime, index=True)
    value: Mapped[float] = mapped_column(Float)
    checksum: Mapped[str] = mapped_column(String(64))  # SHA-256 for integrity

    sensor: Mapped["Sensor"] = relationship(back_populates="readings")

    def compute_checksum(self) -> str:
        """Compute SHA-256 checksum for data integrity."""
        ...

    def verify_integrity(self) -> bool:
        """Verify reading integrity against stored checksum."""
        ...
```

**Dependencies:**
- sqlalchemy
- libremonitor.models.Base

**Example Usage:**
```python
from libremonitor.models.sensor import Sensor, SensorReading, SensorType

sensor = Sensor(
    id="temp-001",
    name="Temperature Sensor 1",
    sensor_type=SensorType.TEMPERATURE,
    location="Production Line A",
    unit="celsius"
)

reading = SensorReading(
    sensor_id="temp-001",
    timestamp=datetime.utcnow(),
    value=25.5,
    checksum=""
)
reading.checksum = reading.compute_checksum()
```

### src/libremonitor/models/validation.py

**Responsibilities:**
- Define ValidationRecord SQLAlchemy model
- Define ValidationType enum (IQ/OQ/PQ)
- Store validation status and evidence references
- Link to audit trail

**Public Interface:**
```python
from sqlalchemy import Column, String, DateTime, Enum, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
from enum import Enum as PyEnum
from typing import Optional
from libremonitor.models import Base

class ValidationType(PyEnum):
    """Validation protocol type."""
    IQ = "iq"  # Installation Qualification
    OQ = "oq"  # Operational Qualification
    PQ = "pq"  # Performance Qualification

class ValidationStatus(PyEnum):
    """Validation record status."""
    DRAFT = "draft"
    IN_PROGRESS = "in_progress"
    PASSED = "passed"
    FAILED = "failed"

class ValidationRecord(Base):
    """Validation protocol record."""
    __tablename__ = "validation_records"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    validation_type: Mapped[ValidationType] = mapped_column(Enum(ValidationType))
    version: Mapped[str] = mapped_column(String(20))
    status: Mapped[ValidationStatus] = mapped_column(Enum(ValidationStatus))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    created_by: Mapped[str] = mapped_column(String(100))
    approved_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    document_path: Mapped[str] = mapped_column(String(255))
    evidence_path: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
```

**Dependencies:**
- sqlalchemy
- libremonitor.models.Base

**Example Usage:**
```python
from libremonitor.models.validation import ValidationRecord, ValidationType, ValidationStatus

record = ValidationRecord(
    validation_type=ValidationType.IQ,
    version="1.0",
    status=ValidationStatus.DRAFT,
    created_by="admin",
    document_path="docs/validation/iq_v1.0.md"
)
```

### src/libremonitor/models/audit.py

**Responsibilities:**
- Define AuditEntry SQLAlchemy model
- Define AuditAction enum for categorizing actions
- Store before/after states for changes
- Capture user and timestamp information

**Public Interface:**
```python
from sqlalchemy import Column, String, DateTime, Enum, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
from enum import Enum as PyEnum
from typing import Optional, Dict, Any
from libremonitor.models import Base

class AuditAction(PyEnum):
    """Audit action type."""
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"
    READ = "read"
    LOGIN = "login"
    LOGOUT = "logout"
    VALIDATION = "validation"
    ANOMALY_DETECTED = "anomaly_detected"
    SECURITY_EVENT = "security_event"

class AuditEntry(Base):
    """Audit trail entry."""
    __tablename__ = "audit_entries"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    action: Mapped[AuditAction] = mapped_column(Enum(AuditAction))
    entity_type: Mapped[str] = mapped_column(String(50))
    entity_id: Mapped[str] = mapped_column(String(100))
    user_id: Mapped[str] = mapped_column(String(100))
    ip_address: Mapped[Optional[str]] = mapped_column(String(45), nullable=True)
    before_state: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    after_state: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    details: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
```

**Dependencies:**
- sqlalchemy
- libremonitor.models.Base

**Example Usage:**
```python
from libremonitor.models.audit import AuditEntry, AuditAction

entry = AuditEntry(
    action=AuditAction.CREATE,
    entity_type="sensor",
    entity_id="temp-001",
    user_id="admin",
    after_state={"name": "Temperature Sensor 1", "location": "Line A"}
)
```

### docker-compose.yml

**Responsibilities:**
- Define PostgreSQL + TimescaleDB service
- Configure volume for data persistence
- Expose database port for development
- Set default credentials for local development

**Public Interface:**
```yaml
version: "3.8"
services:
  postgres:
    image: timescale/timescaledb:latest-pg15
    environment:
      POSTGRES_DB: libremonitor
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

**Dependencies:**
- Docker
- TimescaleDB image

**Example Usage:**
```bash
docker-compose up -d postgres
docker-compose logs postgres
```

## Dependency Contracts (Read-Only)

These interfaces are imported but NOT implemented by this task:

### From task-1: src/libremonitor/config.py

```python
class DatabaseSettings(BaseSettings):
    host: str
    port: int
    name: str
    user: str
    password: str

    @property
    def connection_string(self) -> str: ...

class Settings(BaseSettings):
    database: DatabaseSettings
    ...

def get_settings() -> Settings: ...
```

## Test Expectations

### Unit Tests

Tests should verify:
- [ ] `test_sensor_model_creation`: Sensor model creates with all required fields (id, name, sensor_type, location, unit)
- [ ] `test_sensor_type_enum`: SensorType enum has values TEMPERATURE, HUMIDITY, PRESSURE, VIBRATION
- [ ] `test_sensor_reading_creation`: SensorReading creates with sensor_id, timestamp, value, checksum
- [ ] `test_sensor_reading_compute_checksum`: SensorReading.compute_checksum() returns 64-char hex string
- [ ] `test_sensor_reading_verify_integrity`: SensorReading.verify_integrity() returns True for valid checksum, False for tampered data
- [ ] `test_validation_record_creation`: ValidationRecord creates with validation_type, version, status, created_by
- [ ] `test_validation_type_enum`: ValidationType enum has values IQ, OQ, PQ
- [ ] `test_validation_status_enum`: ValidationStatus enum has values DRAFT, IN_PROGRESS, PASSED, FAILED
- [ ] `test_audit_entry_creation`: AuditEntry creates with action, entity_type, entity_id, user_id
- [ ] `test_audit_action_enum`: AuditAction enum has expected values (CREATE, UPDATE, DELETE, etc.)
- [ ] `test_get_engine_returns_engine`: get_engine() returns SQLAlchemy Engine instance
- [ ] `test_get_session_context_manager`: get_session() yields Session and commits on success
- [ ] `test_get_session_rollback_on_error`: get_session() rolls back transaction on exception
- [ ] `test_sensor_queries_create_sensor`: SensorQueries.create_sensor() persists sensor to database
- [ ] `test_sensor_queries_get_by_id`: SensorQueries.get_sensor_by_id() returns correct sensor or None
- [ ] `test_sensor_queries_readings_by_time_range`: SensorQueries.get_readings_by_time_range() returns readings within range
- [ ] `test_validation_queries_create_record`: ValidationQueries.create_validation_record() persists record
- [ ] `test_validation_queries_get_by_type`: ValidationQueries.get_validation_by_type() filters by ValidationType
- [ ] `test_audit_queries_create_entry`: AuditQueries.create_audit_entry() persists entry
- [ ] `test_audit_queries_by_time_range`: AuditQueries.get_audit_entries_by_time_range() returns entries in range

### Test Data Requirements
- In-memory SQLite database for unit tests (SQLAlchemy supports sqlite:// for testing)
- Sample sensor data: Sensor(id="temp-001", name="Test Sensor", sensor_type=SensorType.TEMPERATURE, ...)
- Sample reading data: Multiple SensorReading objects with different timestamps
- Sample validation records for each ValidationType
- Sample audit entries for different AuditAction types

### Mocking Requirements
- Database connection should use in-memory SQLite for unit tests
- get_settings() should be mocked to return test database configuration
- Timestamps should use fixed values or be parametrized for deterministic tests
