"""Data integrity verification for LibreMonitor.

This module provides cryptographic hashing and integrity verification
for FDA 21 CFR Part 11 compliance.
"""

import hashlib
import json
from enum import Enum
from typing import Any, Dict, List, Optional, TYPE_CHECKING
from dataclasses import dataclass

if TYPE_CHECKING:
    from libremonitor.models.sensor import SensorReading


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
        self.algorithm = algorithm

    def compute_hash(self, data: bytes) -> str:
        """Compute hash of raw bytes."""
        if self.algorithm == HashAlgorithm.SHA256:
            return hashlib.sha256(data).hexdigest()
        elif self.algorithm == HashAlgorithm.SHA512:
            return hashlib.sha512(data).hexdigest()
        else:
            raise ValueError(f"Unsupported algorithm: {self.algorithm}")

    def compute_hash_from_dict(self, data: Dict[str, Any]) -> str:
        """Compute hash of dictionary (deterministic JSON serialization)."""
        # Sort keys for deterministic ordering
        json_str = json.dumps(data, sort_keys=True, separators=(',', ':'))
        return self.compute_hash(json_str.encode('utf-8'))

    def compute_hash_from_string(self, data: str) -> str:
        """Compute hash of string."""
        return self.compute_hash(data.encode('utf-8'))

    def verify(self, data: bytes, expected_hash: str) -> IntegrityResult:
        """Verify data integrity against expected hash."""
        actual_hash = self.compute_hash(data)
        return IntegrityResult(
            valid=(actual_hash == expected_hash),
            expected_hash=expected_hash,
            actual_hash=actual_hash,
            algorithm=self.algorithm,
            details=None if actual_hash == expected_hash else "Hash mismatch detected"
        )

    def verify_dict(self, data: Dict[str, Any], expected_hash: str) -> IntegrityResult:
        """Verify dictionary integrity."""
        actual_hash = self.compute_hash_from_dict(data)
        return IntegrityResult(
            valid=(actual_hash == expected_hash),
            expected_hash=expected_hash,
            actual_hash=actual_hash,
            algorithm=self.algorithm,
            details=None if actual_hash == expected_hash else "Hash mismatch detected"
        )

    def verify_reading(self, reading: "SensorReading") -> IntegrityResult:
        """Verify sensor reading integrity using its stored checksum."""
        checksum_data = f"{reading.sensor_id}:{reading.timestamp.isoformat()}:{reading.value}"
        actual_hash = self.compute_hash_from_string(checksum_data)
        return IntegrityResult(
            valid=(actual_hash == reading.checksum),
            expected_hash=reading.checksum,
            actual_hash=actual_hash,
            algorithm=self.algorithm,
            details=None if actual_hash == reading.checksum else "Sensor reading integrity check failed"
        )

    def compute_chain_hash(self, entries: List[Dict[str, Any]]) -> str:
        """Compute chained hash for audit log integrity.

        Each entry's hash includes the previous entry's hash.
        """
        previous_hash = ""
        for entry in entries:
            # Combine entry with previous hash
            combined = {
                "entry": entry,
                "previous_hash": previous_hash
            }
            previous_hash = self.compute_hash_from_dict(combined)
        return previous_hash

    def verify_chain(
        self,
        entries: List[Dict[str, Any]],
        expected_final_hash: str
    ) -> IntegrityResult:
        """Verify audit log chain integrity."""
        actual_hash = self.compute_chain_hash(entries)
        return IntegrityResult(
            valid=(actual_hash == expected_final_hash),
            expected_hash=expected_final_hash,
            actual_hash=actual_hash,
            algorithm=self.algorithm,
            details=None if actual_hash == expected_final_hash else "Audit chain integrity check failed"
        )


def compute_hash(data: bytes, algorithm: HashAlgorithm = HashAlgorithm.SHA256) -> str:
    """Convenience function to compute hash."""
    checker = IntegrityChecker(algorithm)
    return checker.compute_hash(data)


def verify_hash(
    data: bytes,
    expected_hash: str,
    algorithm: HashAlgorithm = HashAlgorithm.SHA256
) -> bool:
    """Convenience function to verify hash."""
    checker = IntegrityChecker(algorithm)
    result = checker.verify(data, expected_hash)
    return result.valid
