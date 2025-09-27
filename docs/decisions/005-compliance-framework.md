# ADR 005: Compliance Framework Selection

## Status

Accepted

## Context

LibreMonitor is intended for regulated medical device manufacturing environments. We need to determine the appropriate validation approach.

## Decision

We will follow **GAMP 5 Category 4** (configured products) validation guidelines with elements of Category 5 (custom applications).

## Rationale

1. **Risk-based approach**: GAMP 5 emphasizes risk-based validation
2. **Documentation templates**: IQ/OQ/PQ structure is industry standard
3. **21 CFR Part 11**: Audit trail and electronic signature considerations
4. **Traceability**: Requirements linked to test cases

## Implementation

### Validation Documents Generated

- **IQ (Installation Qualification)**: Software installation, configuration
- **OQ (Operational Qualification)**: Functional testing, data integrity
- **PQ (Performance Qualification)**: Real-world operation, throughput

### Audit Trail Requirements

- User identification for all actions
- Timestamp for all records
- Before/after state capture
- Immutable log entries

### Data Integrity (ALCOA+)

- **A**ttributable: User ID captured
- **L**egible: Human-readable formats
- **C**ontemporaneous: Real-time timestamps
- **O**riginal: Checksums for integrity
- **A**ccurate: Validation testing

## Consequences

- validation/generator.py creates protocol documents
- security/audit.py implements 21 CFR Part 11 audit trail
- security/integrity.py provides data integrity verification
