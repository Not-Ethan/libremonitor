# Task 5: Security and Audit Framework

## System Overview

Task 5 implements the security infrastructure for LibreMonitor, providing access control audit logging, data integrity verification, and security event monitoring. This framework ensures compliance with FDA 21 CFR Part 11 requirements for electronic records, including comprehensive audit trails that capture who did what and when. The integrity verification system uses cryptographic hashing to detect unauthorized modifications to critical data. Security configuration files define access control policies and audit settings in YAML format for easy review and modification by compliance teams.

## Files to Implement

### src/libremonitor/security/__init__.py

**Responsibilities:**
- Export security and audit classes
- Provide convenient imports for security functionality

**Public Interface:**
```python
from libremonitor.security.audit import (
    AuditLogger,
    AuditContext,
    log_action,
)
from libremonitor.security.integrity import (
    IntegrityChecker,
    HashAlgorithm,
    compute_hash,
    verify_hash,
)

__all__ = [
    "AuditLogger",
    "AuditContext",
    "log_action",
    "IntegrityChecker",
    "HashAlgorithm",
    "compute_hash",
    "verify_hash",
]
```

**Dependencies:**
- libremonitor.security.audit
- libremonitor.security.integrity

### src/libremonitor/security/audit.py

**Responsibilities:**
- Implement audit logging for all system actions
- Capture user context (user_id, IP address)
- Record before/after states for data changes
- Support filtering and querying audit logs
- Integrate with database audit trail storage

**Public Interface:**
```python
from dataclasses import dataclass
from typing import Optional, Dict, Any, Callable
from datetime import datetime
from contextlib import contextmanager
from functools import wraps
from libremonitor.models.audit import AuditAction, AuditEntry

@dataclass
class AuditContext:
    """Context for audit logging."""
    user_id: str
    ip_address: Optional[str] = None
    session_id: Optional[str] = None

    _current: "AuditContext" = None  # Thread-local current context

    @classmethod
    def get_current(cls) -> Optional["AuditContext"]:
        """Get current audit context."""
        ...

    @classmethod
    def set_current(cls, context: "AuditContext") -> None:
        """Set current audit context."""
        ...

@contextmanager
def audit_context(user_id: str, ip_address: Optional[str] = None):
    """Context manager for setting audit context."""
    ...

class AuditLogger:
    """Handles audit logging operations."""

    def __init__(self) -> None:
        """Initialize audit logger."""
        ...

    def log(
        self,
        action: AuditAction,
        entity_type: str,
        entity_id: str,
        before_state: Optional[Dict[str, Any]] = None,
        after_state: Optional[Dict[str, Any]] = None,
        details: Optional[str] = None
    ) -> AuditEntry:
        """Log an audit entry.

        Uses current AuditContext for user_id and ip_address.
        """
        ...

    def log_create(
        self,
        entity_type: str,
        entity_id: str,
        entity_data: Dict[str, Any]
    ) -> AuditEntry:
        """Log entity creation."""
        ...

    def log_update(
        self,
        entity_type: str,
        entity_id: str,
        before: Dict[str, Any],
        after: Dict[str, Any]
    ) -> AuditEntry:
        """Log entity update with before/after states."""
        ...

    def log_delete(
        self,
        entity_type: str,
        entity_id: str,
        entity_data: Dict[str, Any]
    ) -> AuditEntry:
        """Log entity deletion."""
        ...

    def log_security_event(
        self,
        event_type: str,
        details: str
    ) -> AuditEntry:
        """Log security-related event."""
        ...

def log_action(
    action: AuditAction,
    entity_type: str
) -> Callable:
    """Decorator for automatic audit logging."""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Capture before state, execute, capture after state, log
            ...
        return wrapper
    return decorator

def get_audit_logger() -> AuditLogger:
    """Get singleton audit logger instance."""
    ...
```

**Dependencies:**
- libremonitor.models.audit (AuditAction, AuditEntry)
- libremonitor.database (get_session, AuditQueries)

**Example Usage:**
```python
from libremonitor.security.audit import AuditLogger, audit_context, log_action
from libremonitor.models.audit import AuditAction

# Using context manager
with audit_context(user_id="admin", ip_address="192.168.1.100"):
    logger = AuditLogger()
    logger.log_create(
        entity_type="sensor",
        entity_id="temp-001",
        entity_data={"name": "Temperature Sensor 1"}
    )

# Using decorator
@log_action(AuditAction.UPDATE, entity_type="sensor")
def update_sensor(sensor_id: str, name: str):
    # ... update logic
    pass
```

### src/libremonitor/security/integrity.py

**Responsibilities:**
- Compute cryptographic hashes for data integrity
- Verify data integrity against stored hashes
- Support multiple hash algorithms (SHA-256, SHA-512)
- Detect tampering in sensor readings and audit logs

**Public Interface:**
```python
from enum import Enum
from typing import Any, Dict, List, Optional
from dataclasses import dataclass

class HashAlgorithm(Enum):
    """Supported hash algorithms."""
    SHA256 = "sha256"
    SHA512 = "sha512"

@dataclass
class IntegrityResult:
    """Result of integrity verification."""
    valid: bool
    expected_hash: str
    actual_hash: str
    algorithm: HashAlgorithm
    details: Optional[str] = None

class IntegrityChecker:
    """Handles data integrity verification."""

    def __init__(self, algorithm: HashAlgorithm = HashAlgorithm.SHA256) -> None:
        """Initialize checker with hash algorithm."""
        ...

    def compute_hash(self, data: bytes) -> str:
        """Compute hash of raw bytes."""
        ...

    def compute_hash_from_dict(self, data: Dict[str, Any]) -> str:
        """Compute hash of dictionary (deterministic JSON serialization)."""
        ...

    def compute_hash_from_string(self, data: str) -> str:
        """Compute hash of string."""
        ...

    def verify(self, data: bytes, expected_hash: str) -> IntegrityResult:
        """Verify data integrity against expected hash."""
        ...

    def verify_dict(self, data: Dict[str, Any], expected_hash: str) -> IntegrityResult:
        """Verify dictionary integrity."""
        ...

    def verify_reading(self, reading: "SensorReading") -> IntegrityResult:
        """Verify sensor reading integrity using its stored checksum."""
        ...

    def compute_chain_hash(self, entries: List[Dict[str, Any]]) -> str:
        """Compute chained hash for audit log integrity.

        Each entry's hash includes the previous entry's hash.
        """
        ...

    def verify_chain(
        self,
        entries: List[Dict[str, Any]],
        expected_final_hash: str
    ) -> IntegrityResult:
        """Verify audit log chain integrity."""
        ...

def compute_hash(data: bytes, algorithm: HashAlgorithm = HashAlgorithm.SHA256) -> str:
    """Convenience function to compute hash."""
    ...

def verify_hash(
    data: bytes,
    expected_hash: str,
    algorithm: HashAlgorithm = HashAlgorithm.SHA256
) -> bool:
    """Convenience function to verify hash."""
    ...
```

**Dependencies:**
- hashlib (standard library)
- json (standard library)
- libremonitor.models.sensor (SensorReading)

**Example Usage:**
```python
from libremonitor.security.integrity import IntegrityChecker, HashAlgorithm

checker = IntegrityChecker(HashAlgorithm.SHA256)

# Hash raw data
data = b"sensor reading data"
hash_value = checker.compute_hash(data)

# Verify integrity
result = checker.verify(data, hash_value)
assert result.valid

# Verify sensor reading
from libremonitor.models.sensor import SensorReading
reading = SensorReading(sensor_id="temp-001", value=25.5, ...)
reading.checksum = checker.compute_hash_from_string(f"{reading.sensor_id}:{reading.timestamp}:{reading.value}")
result = checker.verify_reading(reading)
```

### security/access_control.yml

**Responsibilities:**
- Define role-based access control policies
- Specify permissions for each role
- Document access control configuration for compliance audits

**Public Interface:**
```yaml
# LibreMonitor Access Control Configuration
# This file defines role-based access control policies

version: "1.0"

roles:
  admin:
    description: "System administrator with full access"
    permissions:
      - "sensor:read"
      - "sensor:write"
      - "sensor:delete"
      - "validation:read"
      - "validation:write"
      - "validation:approve"
      - "audit:read"
      - "config:read"
      - "config:write"
      - "user:manage"

  operator:
    description: "Production operator with monitoring access"
    permissions:
      - "sensor:read"
      - "validation:read"
      - "audit:read"

  engineer:
    description: "Quality engineer with validation capabilities"
    permissions:
      - "sensor:read"
      - "sensor:write"
      - "validation:read"
      - "validation:write"
      - "audit:read"

  auditor:
    description: "Compliance auditor with read-only access"
    permissions:
      - "sensor:read"
      - "validation:read"
      - "audit:read"
      - "config:read"

# Permission definitions
permissions:
  sensor:read:
    description: "View sensor data and readings"
  sensor:write:
    description: "Create and modify sensors"
  sensor:delete:
    description: "Delete sensors and readings"
  validation:read:
    description: "View validation records"
  validation:write:
    description: "Create and modify validation records"
  validation:approve:
    description: "Approve validation protocols"
  audit:read:
    description: "View audit trail"
  config:read:
    description: "View system configuration"
  config:write:
    description: "Modify system configuration"
  user:manage:
    description: "Manage user accounts and roles"
```

**Dependencies:**
- None (configuration file)

### security/audit_config.yml

**Responsibilities:**
- Configure audit logging behavior
- Specify retention policies
- Define which events to audit

**Public Interface:**
```yaml
# LibreMonitor Audit Configuration
# This file defines audit logging policies

version: "1.0"

# General settings
settings:
  enabled: true
  log_level: "info"  # debug, info, warning, error
  retention_days: 2555  # ~7 years for FDA compliance

# Events to audit
audit_events:
  # Data access
  sensor_read:
    enabled: true
    log_level: "debug"
  sensor_write:
    enabled: true
    log_level: "info"
  sensor_delete:
    enabled: true
    log_level: "warning"

  # Validation activities
  validation_create:
    enabled: true
    log_level: "info"
  validation_approve:
    enabled: true
    log_level: "info"
  validation_reject:
    enabled: true
    log_level: "info"

  # Security events
  login_success:
    enabled: true
    log_level: "info"
  login_failure:
    enabled: true
    log_level: "warning"
  permission_denied:
    enabled: true
    log_level: "warning"
  integrity_violation:
    enabled: true
    log_level: "error"

# Integrity verification
integrity:
  enabled: true
  algorithm: "sha256"
  verify_on_read: false  # Performance consideration
  chain_verification: true  # Enable audit log chaining

# Alerting
alerts:
  enabled: true
  integrity_violation:
    notify: ["admin", "security"]
  login_failure_threshold: 3
  login_failure_window_minutes: 15
```

**Dependencies:**
- None (configuration file)

## Dependency Contracts (Read-Only)

These interfaces are imported but NOT implemented by this task:

### From task-2: src/libremonitor/models/audit.py

```python
class AuditAction(PyEnum):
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
    id: Mapped[int]
    timestamp: Mapped[datetime]
    action: Mapped[AuditAction]
    entity_type: Mapped[str]
    entity_id: Mapped[str]
    user_id: Mapped[str]
    ip_address: Mapped[Optional[str]]
    before_state: Mapped[Optional[Dict[str, Any]]]
    after_state: Mapped[Optional[Dict[str, Any]]]
    details: Mapped[Optional[str]]
```

### From task-2: src/libremonitor/database/queries.py

```python
class AuditQueries:
    @staticmethod
    def create_audit_entry(session: Session, entry: AuditEntry) -> AuditEntry: ...
```

### From task-2: src/libremonitor/database/connection.py

```python
@contextmanager
def get_session() -> Generator[Session, None, None]: ...
```

### From task-2: src/libremonitor/models/sensor.py

```python
class SensorReading(Base):
    sensor_id: Mapped[str]
    timestamp: Mapped[datetime]
    value: Mapped[float]
    checksum: Mapped[str]
```

## Test Expectations

### Unit Tests

Tests should verify:
- [ ] `test_audit_context_creation`: AuditContext creates with user_id and optional ip_address
- [ ] `test_audit_context_manager`: audit_context() sets and clears current context
- [ ] `test_audit_context_get_current`: AuditContext.get_current() returns set context or None
- [ ] `test_audit_logger_log`: AuditLogger.log() creates AuditEntry with correct fields
- [ ] `test_audit_logger_log_create`: log_create() sets action=CREATE and after_state
- [ ] `test_audit_logger_log_update`: log_update() sets before_state and after_state
- [ ] `test_audit_logger_log_delete`: log_delete() sets action=DELETE and before_state
- [ ] `test_audit_logger_log_security_event`: log_security_event() sets action=SECURITY_EVENT
- [ ] `test_log_action_decorator`: @log_action decorator logs before/after function execution
- [ ] `test_hash_algorithm_enum`: HashAlgorithm has SHA256 and SHA512 values
- [ ] `test_integrity_checker_sha256`: IntegrityChecker computes correct SHA-256 hash
- [ ] `test_integrity_checker_sha512`: IntegrityChecker computes correct SHA-512 hash
- [ ] `test_compute_hash_deterministic`: Same input produces same hash
- [ ] `test_compute_hash_from_dict`: Dictionary hashing is deterministic (key order independent)
- [ ] `test_verify_valid`: verify() returns valid=True for matching hash
- [ ] `test_verify_invalid`: verify() returns valid=False for non-matching hash
- [ ] `test_verify_reading`: verify_reading() validates SensorReading checksum
- [ ] `test_verify_reading_tampered`: verify_reading() detects tampered reading
- [ ] `test_compute_chain_hash`: Chain hash includes all entries
- [ ] `test_verify_chain_valid`: verify_chain() returns valid for intact chain
- [ ] `test_verify_chain_tampered`: verify_chain() detects tampered entry in chain
- [ ] `test_compute_hash_function`: compute_hash() convenience function works correctly
- [ ] `test_verify_hash_function`: verify_hash() convenience function works correctly

### Test Data Requirements
- Known hash values for test data (pre-computed)
- Sample audit entries with before/after states
- Sample SensorReading objects with valid checksums
- Sample SensorReading objects with invalid (tampered) checksums
- Chain of audit entries for chain verification testing

### Mocking Requirements
- Database session should be mocked for audit logging tests
- AuditQueries.create_audit_entry should be mocked
- Thread-local storage for AuditContext should be tested in isolation
- No external services need to be mocked
