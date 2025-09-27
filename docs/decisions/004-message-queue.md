# ADR 004: Message Queue Selection

## Status

Accepted

## Context

LibreMonitor needs to ingest sensor data from manufacturing equipment. Options include MQTT, Kafka, AWS Kinesis, and direct HTTP.

## Decision

We will use **MQTT** (Message Queuing Telemetry Transport) as the primary ingestion protocol.

## Rationale

1. **Industry standard**: MQTT is the de facto IoT protocol
2. **Lightweight**: Minimal overhead for constrained devices
3. **QoS levels**: Supports exactly-once delivery (QoS 2)
4. **AWS compatibility**: AWS IoT Core uses MQTT natively
5. **Ecosystem**: Extensive client library support (paho-mqtt)

## Alternatives Considered

### Apache Kafka
- Pros: High throughput, replay capability
- Cons: Overkill for sensor volume, complex setup

### AWS Kinesis
- Pros: Managed service, AWS integration
- Cons: Vendor lock-in, no standard protocol

### HTTP/REST
- Pros: Simple, universal
- Cons: Inefficient for high-frequency data, no push capability

## Consequences

- paho-mqtt client library for Python
- Mosquitto broker for local development
- AWS IoT Core for production deployment
- Topic structure: sensors/{sensor_id}/readings
