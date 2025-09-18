# LibreMonitor

A manufacturing line monitoring and validation system designed for regulated medical device environments. LibreMonitor provides real-time IoT sensor data collection, automated SQL-based quality analytics, and computerized system validation (CSV) documentation generation—demonstrating the core competencies required for systems engineering in highly regulated biotechnology manufacturing.

## Why This Fits the Role

This project directly addresses the key responsibilities outlined in the Abbott Systems Engineering Internship:

- **Computerized System Validation**: Implements CSV-compliant audit trails, validation protocols, and 21 CFR Part 11 considerations
- **Industry 4.0 / IoT**: Real-time sensor data ingestion from manufacturing equipment with MQTT/IoT protocols
- **SQL Database Querying**: Advanced analytics on manufacturing data with automated reporting
- **Automated Software Testing**: Comprehensive test suite with validation evidence generation
- **Machine Monitoring System Development**: Core focus on manufacturing line health and anomaly detection
- **Regulated Environment Compliance**: Built with medical device quality system requirements (IEC 62304, ISO 13485) as architectural drivers

## Key Features

### 1. IoT Sensor Data Pipeline
Real-time ingestion of manufacturing sensor data (temperature, humidity, pressure, vibration) using MQTT protocol. Implements exactly-once delivery guarantees and data integrity validation required in regulated environments. Stores time-series data with full traceability.

### 2. Automated Validation Protocol Generator
Generates Installation Qualification (IQ), Operational Qualification (OQ), and Performance Qualification (PQ) documentation from system configuration. Produces audit-ready CSV artifacts including test scripts, expected results, and evidence templates compliant with GAMP 5 guidelines.

### 3. Manufacturing Anomaly Detection Engine
SQL-based statistical process control (SPC) analytics that detect out-of-specification conditions. Implements control charts, trend analysis, and automated alerting with full audit trail of all detections and responses.

### 4. Cybersecurity Assessment Framework
Implements security controls aligned with medical device cybersecurity guidance (FDA premarket cybersecurity). Includes access control audit logging, data integrity verification, and vulnerability assessment documentation.

### 5. Compliance Reporting Dashboard (CLI)
Command-line reporting tool that generates validation status reports, sensor health summaries, and compliance metrics. Outputs structured data for integration with enterprise quality systems.

## Keyword Coverage Report

### Tier 1 - Core Architecture
| Keyword | Integration | Justification |
|---------|-------------|---------------|
| Python | Primary language | Industry standard for IoT/data systems, strong in regulated environments |
| SQL/Database | PostgreSQL with SQLAlchemy | Manufacturing data storage, audit trails, analytics queries |
| IoT | MQTT client + sensor simulation | Core Industry 4.0 requirement from JD |
| Automated Testing | pytest + validation framework | Directly supports CSV testing requirements |
| System Lifecycle | Built-in IQ/OQ/PQ generation | Core computerized system validation deliverable |

### Tier 2 - Surface Integration
| Keyword | File Type | Purpose |
|---------|-----------|---------|
| Docker | Dockerfile, docker-compose.yml | Containerized deployment for reproducibility |
| CI/CD | .github/workflows/ | Automated testing and validation evidence |
| Cloud Architecture | terraform/ configs | AWS IoT Core configuration templates |
| Machine Learning | models/ directory | Anomaly detection model scaffolding |
| Cybersecurity | security/ configs | Access control and audit configurations |

### Tier 3 - Documentation Only (ADRs)
| Topic | ADR Focus |
|-------|-----------|
| Cloud Provider Selection | AWS vs Azure for medical device IoT (chose AWS IoT Core) |
| Database Selection | Time-series vs relational (chose PostgreSQL with TimescaleDB extension) |
| ML Framework | TensorFlow vs PyTorch vs statistical methods (chose statistical SPC first) |
| Message Queue | MQTT vs Kafka vs cloud-native (chose MQTT for IoT standard compliance) |
| Compliance Framework | GAMP 5 category selection and validation approach |

### Not Covered
| Keyword | Reason |
|---------|--------|
| Frontend frameworks (React/Angular/Vue) | Backend/systems role—no UI required in JD |
| Mobile development | Not mentioned in requirements |
| Kubernetes | Over-engineering for internship-scope system; Docker sufficient |
| GraphQL | REST adequate for machine-to-machine IoT communication |
