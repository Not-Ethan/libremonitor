# ADR 002: Database Selection

## Status

Accepted

## Context

LibreMonitor needs to store:
1. Time-series sensor readings (high volume, time-based queries)
2. Relational data (sensors, validation records, audit trail)
3. Configuration data

## Decision

We will use **PostgreSQL 15+ with TimescaleDB extension**.

## Rationale

1. **Single database**: Avoids complexity of separate time-series and relational stores
2. **TimescaleDB**: Provides hypertables for efficient time-series storage
3. **SQLAlchemy support**: Full ORM compatibility
4. **Compliance**: PostgreSQL is widely accepted in regulated environments
5. **Audit trail**: Native support for JSONB columns for before/after states

## Alternatives Considered

### InfluxDB + PostgreSQL
- Pros: Purpose-built for time-series
- Cons: Two databases to manage, more complex queries

### MongoDB
- Pros: Flexible schema
- Cons: Less suitable for audit trail compliance, weaker transaction support

### Amazon Timestream
- Pros: Serverless, automatic scaling
- Cons: Vendor lock-in, higher cost, requires AWS

## Consequences

- Docker setup includes TimescaleDB image
- Hypertables configured for sensor_readings table
- Standard PostgreSQL tools work for administration
