# ADR 001: Cloud Provider Selection

## Status

Accepted

## Context

LibreMonitor requires a cloud backend for IoT device management, data ingestion at scale, and potential ML-based anomaly detection. We need to select between AWS, Azure, and GCP.

## Decision

We will use **AWS** as the primary cloud provider, specifically:
- AWS IoT Core for device management and MQTT
- Amazon Timestream or RDS PostgreSQL for time-series storage
- AWS Lambda for event processing

## Rationale

1. **AWS IoT Core maturity**: Most established IoT platform with extensive device SDK support
2. **FDA compliance**: AWS has specific healthcare compliance offerings (HIPAA eligible services)
3. **Cost efficiency**: Pay-per-message pricing aligns with sensor data volumes
4. **Integration**: Strong integration with analytics and ML services

## Alternatives Considered

### Azure IoT Hub
- Pros: Strong enterprise integration, good for Microsoft shops
- Cons: Higher base cost, less flexible pricing

### Google Cloud IoT Core
- Pros: Strong ML/AI integration
- Cons: Deprecated as of 2023, not recommended for new projects

## Consequences

- Team needs AWS expertise
- Terraform modules target AWS services
- Local development uses AWS-compatible alternatives (Mosquitto, PostgreSQL)
