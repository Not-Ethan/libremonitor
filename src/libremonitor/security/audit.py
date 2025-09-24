"""Audit logging for LibreMonitor.

This module provides audit logging for FDA 21 CFR Part 11 compliance,
capturing user context, before/after states for data changes, and
supporting filtering and querying audit logs.
"""

from dataclasses import dataclass
from typing import Optional, Dict, Any, Callable
from datetime import datetime
from contextlib import contextmanager
from functools import wraps
import threading

from libremonitor.models.audit import AuditAction, AuditEntry
from libremonitor.database.connection import get_session
from libremonitor.database.queries import AuditQueries


# Thread-local storage for audit context
_context_local = threading.local()


@dataclass
class AuditContext:
    """Context for audit logging."""
    user_id: str
    ip_address: Optional[str] = None
    session_id: Optional[str] = None

    @classmethod
    def get_current(cls) -> Optional["AuditContext"]:
        """Get current audit context."""
        return getattr(_context_local, 'current_context', None)

    @classmethod
    def set_current(cls, context: Optional["AuditContext"]) -> None:
        """Set current audit context."""
        _context_local.current_context = context


@contextmanager
def audit_context(user_id: str, ip_address: Optional[str] = None):
    """Context manager for setting audit context."""
    ctx = AuditContext(user_id=user_id, ip_address=ip_address)
    previous = AuditContext.get_current()
    AuditContext.set_current(ctx)
    try:
        yield ctx
    finally:
        AuditContext.set_current(previous)


class AuditLogger:
    """Handles audit logging operations."""

    def __init__(self) -> None:
        """Initialize audit logger."""
        pass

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
        ctx = AuditContext.get_current()
        user_id = ctx.user_id if ctx else "system"
        ip_address = ctx.ip_address if ctx else None

        entry = AuditEntry(
            timestamp=datetime.utcnow(),
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            user_id=user_id,
            ip_address=ip_address,
            before_state=before_state,
            after_state=after_state,
            details=details
        )

        with get_session() as session:
            AuditQueries.create_audit_entry(session, entry)

        return entry

    def log_create(
        self,
        entity_type: str,
        entity_id: str,
        entity_data: Dict[str, Any]
    ) -> AuditEntry:
        """Log entity creation."""
        return self.log(
            action=AuditAction.CREATE,
            entity_type=entity_type,
            entity_id=entity_id,
            before_state=None,
            after_state=entity_data,
            details=f"Created {entity_type} with id {entity_id}"
        )

    def log_update(
        self,
        entity_type: str,
        entity_id: str,
        before: Dict[str, Any],
        after: Dict[str, Any]
    ) -> AuditEntry:
        """Log entity update with before/after states."""
        return self.log(
            action=AuditAction.UPDATE,
            entity_type=entity_type,
            entity_id=entity_id,
            before_state=before,
            after_state=after,
            details=f"Updated {entity_type} with id {entity_id}"
        )

    def log_delete(
        self,
        entity_type: str,
        entity_id: str,
        entity_data: Dict[str, Any]
    ) -> AuditEntry:
        """Log entity deletion."""
        return self.log(
            action=AuditAction.DELETE,
            entity_type=entity_type,
            entity_id=entity_id,
            before_state=entity_data,
            after_state=None,
            details=f"Deleted {entity_type} with id {entity_id}"
        )

    def log_security_event(
        self,
        event_type: str,
        details: str
    ) -> AuditEntry:
        """Log security-related event."""
        return self.log(
            action=AuditAction.SECURITY_EVENT,
            entity_type=event_type,
            entity_id="",
            before_state=None,
            after_state=None,
            details=details
        )


def log_action(
    action: AuditAction,
    entity_type: str
) -> Callable:
    """Decorator for automatic audit logging."""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            logger = get_audit_logger()
            # Capture entity_id from first positional arg if available
            entity_id = args[0] if args else kwargs.get('entity_id', 'unknown')

            # Execute the function
            result = func(*args, **kwargs)

            # Log the action
            logger.log(
                action=action,
                entity_type=entity_type,
                entity_id=str(entity_id),
                details=f"Executed {func.__name__}"
            )

            return result
        return wrapper
    return decorator


# Singleton audit logger instance
_audit_logger: Optional[AuditLogger] = None


def get_audit_logger() -> AuditLogger:
    """Get singleton audit logger instance."""
    global _audit_logger
    if _audit_logger is None:
        _audit_logger = AuditLogger()
    return _audit_logger
