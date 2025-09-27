"""Tests for security audit logging and data integrity modules."""

import hashlib
import json
from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

import pytest

from libremonitor.security.integrity import (
    HashAlgorithm,
    IntegrityChecker,
    IntegrityResult,
    compute_hash,
    verify_hash,
)
from libremonitor.security.audit import (
    AuditContext,
    AuditLogger,
    audit_context,
    get_audit_logger,
    log_action,
)
from libremonitor.models.audit import AuditAction


class TestHashAlgorithm:
    """Tests for HashAlgorithm enum."""

    def test_sha256_value(self):
        """Test SHA256 enum value."""
        assert HashAlgorithm.SHA256.value == "sha256"

    def test_sha512_value(self):
        """Test SHA512 enum value."""
        assert HashAlgorithm.SHA512.value == "sha512"


class TestIntegrityResult:
    """Tests for IntegrityResult dataclass."""

    def test_valid_result(self):
        """Test valid integrity result."""
        result = IntegrityResult(
            valid=True,
            expected_hash="abc123",
            actual_hash="abc123",
            algorithm=HashAlgorithm.SHA256,
        )
        assert result.valid is True
        assert result.details is None

    def test_invalid_result(self):
        """Test invalid integrity result."""
        result = IntegrityResult(
            valid=False,
            expected_hash="abc123",
            actual_hash="xyz789",
            algorithm=HashAlgorithm.SHA256,
            details="Hash mismatch detected",
        )
        assert result.valid is False
        assert result.details == "Hash mismatch detected"


class TestIntegrityChecker:
    """Tests for IntegrityChecker class."""

    @pytest.fixture
    def checker_sha256(self):
        """Create SHA256 integrity checker."""
        return IntegrityChecker(HashAlgorithm.SHA256)

    @pytest.fixture
    def checker_sha512(self):
        """Create SHA512 integrity checker."""
        return IntegrityChecker(HashAlgorithm.SHA512)

    def test_init_default(self):
        """Test default initialization uses SHA256."""
        checker = IntegrityChecker()
        assert checker.algorithm == HashAlgorithm.SHA256

    def test_init_sha512(self):
        """Test SHA512 initialization."""
        checker = IntegrityChecker(HashAlgorithm.SHA512)
        assert checker.algorithm == HashAlgorithm.SHA512

    def test_compute_hash_sha256(self, checker_sha256):
        """Test SHA256 hash computation."""
        data = b"test data"
        expected = hashlib.sha256(data).hexdigest()
        actual = checker_sha256.compute_hash(data)
        assert actual == expected

    def test_compute_hash_sha512(self, checker_sha512):
        """Test SHA512 hash computation."""
        data = b"test data"
        expected = hashlib.sha512(data).hexdigest()
        actual = checker_sha512.compute_hash(data)
        assert actual == expected

    def test_compute_hash_from_dict(self, checker_sha256):
        """Test hash computation from dictionary."""
        data = {"key1": "value1", "key2": "value2"}
        hash1 = checker_sha256.compute_hash_from_dict(data)

        # Same data, different key order should produce same hash
        data2 = {"key2": "value2", "key1": "value1"}
        hash2 = checker_sha256.compute_hash_from_dict(data2)

        assert hash1 == hash2

    def test_compute_hash_from_string(self, checker_sha256):
        """Test hash computation from string."""
        data = "test string"
        expected = hashlib.sha256(data.encode("utf-8")).hexdigest()
        actual = checker_sha256.compute_hash_from_string(data)
        assert actual == expected

    def test_verify_valid_data(self, checker_sha256):
        """Test verification of valid data."""
        data = b"test data"
        expected_hash = checker_sha256.compute_hash(data)

        result = checker_sha256.verify(data, expected_hash)

        assert result.valid is True
        assert result.expected_hash == expected_hash
        assert result.actual_hash == expected_hash
        assert result.details is None

    def test_verify_invalid_data(self, checker_sha256):
        """Test verification of invalid data."""
        data = b"test data"
        wrong_hash = "wrong_hash_value"

        result = checker_sha256.verify(data, wrong_hash)

        assert result.valid is False
        assert result.expected_hash == wrong_hash
        assert result.actual_hash != wrong_hash
        assert "mismatch" in result.details.lower()

    def test_verify_dict_valid(self, checker_sha256):
        """Test dictionary verification with valid data."""
        data = {"sensor_id": "temp-001", "value": 25.5}
        expected_hash = checker_sha256.compute_hash_from_dict(data)

        result = checker_sha256.verify_dict(data, expected_hash)

        assert result.valid is True

    def test_verify_dict_invalid(self, checker_sha256):
        """Test dictionary verification with modified data."""
        data = {"sensor_id": "temp-001", "value": 25.5}
        expected_hash = checker_sha256.compute_hash_from_dict(data)

        # Modify data
        data["value"] = 30.0
        result = checker_sha256.verify_dict(data, expected_hash)

        assert result.valid is False

    def test_compute_chain_hash_empty(self, checker_sha256):
        """Test chain hash with empty entries."""
        result = checker_sha256.compute_chain_hash([])
        assert result == ""

    def test_compute_chain_hash_single(self, checker_sha256):
        """Test chain hash with single entry."""
        entries = [{"id": 1, "action": "create"}]
        result = checker_sha256.compute_chain_hash(entries)
        assert len(result) == 64  # SHA256 hex length

    def test_compute_chain_hash_multiple(self, checker_sha256):
        """Test chain hash with multiple entries."""
        entries = [
            {"id": 1, "action": "create"},
            {"id": 2, "action": "update"},
            {"id": 3, "action": "delete"},
        ]
        result = checker_sha256.compute_chain_hash(entries)
        assert len(result) == 64

    def test_verify_chain_valid(self, checker_sha256):
        """Test chain verification with valid chain."""
        entries = [
            {"id": 1, "action": "create"},
            {"id": 2, "action": "update"},
        ]
        expected_hash = checker_sha256.compute_chain_hash(entries)

        result = checker_sha256.verify_chain(entries, expected_hash)

        assert result.valid is True

    def test_verify_chain_tampered(self, checker_sha256):
        """Test chain verification with tampered entries."""
        entries = [
            {"id": 1, "action": "create"},
            {"id": 2, "action": "update"},
        ]
        expected_hash = checker_sha256.compute_chain_hash(entries)

        # Tamper with entry
        entries[0]["action"] = "delete"

        result = checker_sha256.verify_chain(entries, expected_hash)

        assert result.valid is False


class TestIntegrityConvenienceFunctions:
    """Tests for convenience hash functions."""

    def test_compute_hash_default(self):
        """Test compute_hash with default algorithm."""
        data = b"test data"
        result = compute_hash(data)
        expected = hashlib.sha256(data).hexdigest()
        assert result == expected

    def test_compute_hash_sha512(self):
        """Test compute_hash with SHA512."""
        data = b"test data"
        result = compute_hash(data, HashAlgorithm.SHA512)
        expected = hashlib.sha512(data).hexdigest()
        assert result == expected

    def test_verify_hash_valid(self):
        """Test verify_hash with valid data."""
        data = b"test data"
        hash_value = hashlib.sha256(data).hexdigest()
        assert verify_hash(data, hash_value) is True

    def test_verify_hash_invalid(self):
        """Test verify_hash with invalid data."""
        data = b"test data"
        assert verify_hash(data, "wrong_hash") is False


class TestAuditContext:
    """Tests for AuditContext class."""

    def test_create_context(self):
        """Test creating audit context."""
        ctx = AuditContext(
            user_id="user@example.com",
            ip_address="192.168.1.1",
            session_id="sess-123",
        )
        assert ctx.user_id == "user@example.com"
        assert ctx.ip_address == "192.168.1.1"
        assert ctx.session_id == "sess-123"

    def test_context_defaults(self):
        """Test context default values."""
        ctx = AuditContext(user_id="user")
        assert ctx.ip_address is None
        assert ctx.session_id is None

    def test_get_current_no_context(self):
        """Test getting current context when none set."""
        AuditContext.set_current(None)
        assert AuditContext.get_current() is None

    def test_set_and_get_current(self):
        """Test setting and getting current context."""
        ctx = AuditContext(user_id="test-user")
        AuditContext.set_current(ctx)

        current = AuditContext.get_current()
        assert current is not None
        assert current.user_id == "test-user"

        # Clean up
        AuditContext.set_current(None)


class TestAuditContextManager:
    """Tests for audit_context context manager."""

    def test_context_manager_basic(self):
        """Test basic context manager usage."""
        with audit_context("test-user") as ctx:
            assert ctx.user_id == "test-user"
            current = AuditContext.get_current()
            assert current is not None
            assert current.user_id == "test-user"

        # Context should be restored after exit
        assert AuditContext.get_current() is None

    def test_context_manager_with_ip(self):
        """Test context manager with IP address."""
        with audit_context("user", ip_address="10.0.0.1") as ctx:
            assert ctx.ip_address == "10.0.0.1"

    def test_context_manager_nested(self):
        """Test nested context managers."""
        with audit_context("outer-user") as outer:
            assert AuditContext.get_current().user_id == "outer-user"

            with audit_context("inner-user") as inner:
                assert AuditContext.get_current().user_id == "inner-user"

            # Should restore outer context
            assert AuditContext.get_current().user_id == "outer-user"


class TestAuditLogger:
    """Tests for AuditLogger class."""

    @pytest.fixture
    def logger(self):
        """Create audit logger."""
        return AuditLogger()

    @patch("libremonitor.security.audit.get_session")
    @patch("libremonitor.security.audit.AuditQueries")
    def test_log_basic(self, mock_queries, mock_session, logger):
        """Test basic logging."""
        mock_session.return_value.__enter__ = MagicMock(return_value=MagicMock())
        mock_session.return_value.__exit__ = MagicMock(return_value=False)

        with audit_context("test-user"):
            entry = logger.log(
                action=AuditAction.CREATE,
                entity_type="sensor",
                entity_id="temp-001",
                details="Created sensor",
            )

        assert entry.action == AuditAction.CREATE
        assert entry.entity_type == "sensor"
        assert entry.entity_id == "temp-001"
        assert entry.user_id == "test-user"

    @patch("libremonitor.security.audit.get_session")
    @patch("libremonitor.security.audit.AuditQueries")
    def test_log_with_states(self, mock_queries, mock_session, logger):
        """Test logging with before/after states."""
        mock_session.return_value.__enter__ = MagicMock(return_value=MagicMock())
        mock_session.return_value.__exit__ = MagicMock(return_value=False)

        before = {"value": 25.0}
        after = {"value": 30.0}

        with audit_context("test-user"):
            entry = logger.log(
                action=AuditAction.UPDATE,
                entity_type="reading",
                entity_id="read-001",
                before_state=before,
                after_state=after,
            )

        assert entry.before_state == before
        assert entry.after_state == after

    @patch("libremonitor.security.audit.get_session")
    @patch("libremonitor.security.audit.AuditQueries")
    def test_log_create(self, mock_queries, mock_session, logger):
        """Test log_create convenience method."""
        mock_session.return_value.__enter__ = MagicMock(return_value=MagicMock())
        mock_session.return_value.__exit__ = MagicMock(return_value=False)

        entity_data = {"name": "Temperature Sensor", "type": "temperature"}

        with audit_context("test-user"):
            entry = logger.log_create(
                entity_type="sensor",
                entity_id="temp-001",
                entity_data=entity_data,
            )

        assert entry.action == AuditAction.CREATE
        assert entry.before_state is None
        assert entry.after_state == entity_data

    @patch("libremonitor.security.audit.get_session")
    @patch("libremonitor.security.audit.AuditQueries")
    def test_log_update(self, mock_queries, mock_session, logger):
        """Test log_update convenience method."""
        mock_session.return_value.__enter__ = MagicMock(return_value=MagicMock())
        mock_session.return_value.__exit__ = MagicMock(return_value=False)

        before = {"name": "Temp Sensor"}
        after = {"name": "Temperature Sensor"}

        with audit_context("test-user"):
            entry = logger.log_update(
                entity_type="sensor",
                entity_id="temp-001",
                before=before,
                after=after,
            )

        assert entry.action == AuditAction.UPDATE
        assert entry.before_state == before
        assert entry.after_state == after

    @patch("libremonitor.security.audit.get_session")
    @patch("libremonitor.security.audit.AuditQueries")
    def test_log_delete(self, mock_queries, mock_session, logger):
        """Test log_delete convenience method."""
        mock_session.return_value.__enter__ = MagicMock(return_value=MagicMock())
        mock_session.return_value.__exit__ = MagicMock(return_value=False)

        entity_data = {"name": "Old Sensor"}

        with audit_context("test-user"):
            entry = logger.log_delete(
                entity_type="sensor",
                entity_id="temp-001",
                entity_data=entity_data,
            )

        assert entry.action == AuditAction.DELETE
        assert entry.before_state == entity_data
        assert entry.after_state is None

    @patch("libremonitor.security.audit.get_session")
    @patch("libremonitor.security.audit.AuditQueries")
    def test_log_security_event(self, mock_queries, mock_session, logger):
        """Test log_security_event convenience method."""
        mock_session.return_value.__enter__ = MagicMock(return_value=MagicMock())
        mock_session.return_value.__exit__ = MagicMock(return_value=False)

        with audit_context("test-user"):
            entry = logger.log_security_event(
                event_type="login_failure",
                details="Invalid password attempt",
            )

        assert entry.action == AuditAction.SECURITY_EVENT
        assert entry.entity_type == "login_failure"
        assert entry.details == "Invalid password attempt"


class TestGetAuditLogger:
    """Tests for get_audit_logger function."""

    def test_returns_logger(self):
        """Test that function returns AuditLogger."""
        logger = get_audit_logger()
        assert isinstance(logger, AuditLogger)

    def test_returns_singleton(self):
        """Test that function returns same instance."""
        logger1 = get_audit_logger()
        logger2 = get_audit_logger()
        assert logger1 is logger2


class TestLogActionDecorator:
    """Tests for log_action decorator."""

    @patch("libremonitor.security.audit.get_session")
    @patch("libremonitor.security.audit.AuditQueries")
    def test_decorator_logs_action(self, mock_queries, mock_session):
        """Test decorator logs the action."""
        mock_session.return_value.__enter__ = MagicMock(return_value=MagicMock())
        mock_session.return_value.__exit__ = MagicMock(return_value=False)

        @log_action(AuditAction.READ, "sensor")
        def read_sensor(sensor_id):
            return {"id": sensor_id, "value": 25.0}

        with audit_context("test-user"):
            result = read_sensor("temp-001")

        assert result == {"id": "temp-001", "value": 25.0}
        mock_queries.create_audit_entry.assert_called()

    @patch("libremonitor.security.audit.get_session")
    @patch("libremonitor.security.audit.AuditQueries")
    def test_decorator_preserves_return_value(self, mock_queries, mock_session):
        """Test decorator preserves function return value."""
        mock_session.return_value.__enter__ = MagicMock(return_value=MagicMock())
        mock_session.return_value.__exit__ = MagicMock(return_value=False)

        @log_action(AuditAction.CREATE, "reading")
        def create_reading(value):
            return {"value": value, "status": "created"}

        with audit_context("test-user"):
            result = create_reading(25.5)

        assert result["value"] == 25.5
        assert result["status"] == "created"
