# Task 9: Documentation and Terraform

## System Overview

Task 9 completes the LibreMonitor project by creating comprehensive documentation, architectural decision records (ADRs), and AWS IoT Core Terraform configuration scaffolding. The README provides complete usage instructions and project overview, while ADRs document key technical decisions for future maintainers. The Terraform configurations provide infrastructure-as-code templates for deploying LibreMonitor's IoT components to AWS, demonstrating cloud architecture knowledge without requiring actual cloud deployment.

## Files to Implement

### README.md

**Responsibilities:**
- Project overview and purpose
- Installation instructions
- Quick start guide
- CLI command reference
- Architecture overview
- Development setup
- Testing instructions
- Deployment guide

**Public Interface:**
```markdown
# LibreMonitor

A manufacturing line monitoring and validation system designed for regulated medical device environments. LibreMonitor provides real-time IoT sensor data collection, automated SQL-based quality analytics, and computerized system validation (CSV) documentation generation.

## Features

- **IoT Sensor Data Pipeline**: Real-time ingestion via MQTT with data integrity validation
- **Statistical Process Control**: X-bar and R-charts with Western Electric rules
- **Anomaly Detection**: Automated out-of-specification detection with alerting
- **Validation Protocol Generator**: GAMP 5 compliant IQ/OQ/PQ documentation
- **Audit Trail**: 21 CFR Part 11 compliant electronic records
- **CLI Interface**: Full command-line tool for all operations

## Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL 15+ with TimescaleDB extension
- Docker and Docker Compose (optional)

### Installation

```bash
# Clone repository
git clone https://github.com/yourorg/libremonitor.git
cd libremonitor

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install package
pip install -e ".[dev]"

# Copy environment template
cp .env.example .env
```

### Using Docker (Recommended)

```bash
# Start database and MQTT broker
docker-compose up -d postgres mosquitto

# Initialize database
libremonitor db init

# Start sensor simulation
libremonitor mqtt simulate --sensors 5
```

## CLI Commands

### Database Management

```bash
libremonitor db init              # Initialize database schema
libremonitor db status            # Show connection status
```

### MQTT Operations

```bash
libremonitor mqtt simulate        # Simulate sensor data
libremonitor mqtt collect         # Collect from MQTT broker
```

### Validation Documents

```bash
libremonitor validate generate --type iq --author "John Smith"
libremonitor validate status
```

### Reports

```bash
libremonitor report compliance --format json
libremonitor report sensor-health
libremonitor report audit --start 2024-01-01
```

## Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  MQTT Broker    │────▶│  LibreMonitor   │────▶│  PostgreSQL +   │
│  (Mosquitto)    │     │  Data Collector │     │  TimescaleDB    │
└─────────────────┘     └─────────────────┘     └─────────────────┘
                               │
                    ┌──────────┴──────────┐
                    │                     │
              ┌─────▼─────┐        ┌─────▼─────┐
              │    SPC    │        │ Validation│
              │ Analytics │        │ Generator │
              └───────────┘        └───────────┘
```

## Development

### Running Tests

```bash
pytest tests/ -v --cov=src/libremonitor
```

### Code Quality

```bash
black src tests                   # Format code
ruff check src tests              # Lint code
mypy src                          # Type check
```

## License

MIT License - See LICENSE file for details.
```

**Dependencies:**
- None (documentation file)

### docs/decisions/001-cloud-provider.md

**Responsibilities:**
- Document AWS vs Azure decision for IoT backend
- Explain selection criteria and trade-offs

**Public Interface:**
```markdown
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
```

**Dependencies:**
- None (documentation file)

### docs/decisions/002-database-selection.md

**Responsibilities:**
- Document PostgreSQL + TimescaleDB decision
- Compare with pure time-series databases

**Public Interface:**
```markdown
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
```

**Dependencies:**
- None (documentation file)

### docs/decisions/003-ml-framework.md

**Responsibilities:**
- Document statistical SPC vs ML decision
- Explain progressive complexity approach

**Public Interface:**
```markdown
# ADR 003: ML Framework Selection

## Status

Accepted

## Context

LibreMonitor needs anomaly detection for manufacturing sensor data. Options range from classical statistical methods to deep learning.

## Decision

We will implement **statistical process control (SPC) first**, with ML as a future enhancement.

## Rationale

1. **Interpretability**: SPC methods (control charts, Western Electric rules) are understood by quality engineers
2. **Regulatory acceptance**: Statistical methods have established validation approaches
3. **Data requirements**: SPC works with small datasets; ML needs significant training data
4. **Auditability**: Statistical thresholds are deterministic and documentable

## Implementation

Phase 1 (Current):
- X-bar and R control charts
- Z-score outlier detection
- Linear trend analysis

Phase 2 (Future):
- scikit-learn for classification
- Isolation Forest for anomaly detection
- LSTM for sequence prediction

## Consequences

- analytics/spc.py implements statistical methods
- models/anomaly_detection/ scaffolds future ML integration
- No ML dependencies in initial release
```

**Dependencies:**
- None (documentation file)

### docs/decisions/004-message-queue.md

**Responsibilities:**
- Document MQTT selection over Kafka
- Explain IoT protocol considerations

**Public Interface:**
```markdown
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
```

**Dependencies:**
- None (documentation file)

### docs/decisions/005-compliance-framework.md

**Responsibilities:**
- Document GAMP 5 category selection
- Explain validation approach

**Public Interface:**
```markdown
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
```

**Dependencies:**
- None (documentation file)

### terraform/main.tf

**Responsibilities:**
- Define AWS IoT Core resources
- Configure IoT policies and rules
- Set up data ingestion pipeline

**Public Interface:**
```hcl
# LibreMonitor AWS IoT Core Infrastructure
# This is a scaffolding template - review and customize before deployment

terraform {
  required_version = ">= 1.0.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# IoT Thing Type
resource "aws_iot_thing_type" "sensor" {
  name = "${var.project_name}-sensor"

  properties {
    description           = "LibreMonitor manufacturing sensor"
    searchable_attributes = ["sensor_type", "location"]
  }
}

# IoT Policy
resource "aws_iot_policy" "sensor_policy" {
  name = "${var.project_name}-sensor-policy"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = ["iot:Connect"]
        Resource = "arn:aws:iot:${var.aws_region}:${data.aws_caller_identity.current.account_id}:client/$${iot:Connection.Thing.ThingName}"
      },
      {
        Effect   = "Allow"
        Action   = ["iot:Publish"]
        Resource = "arn:aws:iot:${var.aws_region}:${data.aws_caller_identity.current.account_id}:topic/sensors/$${iot:Connection.Thing.ThingName}/*"
      },
      {
        Effect   = "Allow"
        Action   = ["iot:Subscribe"]
        Resource = "arn:aws:iot:${var.aws_region}:${data.aws_caller_identity.current.account_id}:topicfilter/commands/$${iot:Connection.Thing.ThingName}/*"
      },
      {
        Effect   = "Allow"
        Action   = ["iot:Receive"]
        Resource = "arn:aws:iot:${var.aws_region}:${data.aws_caller_identity.current.account_id}:topic/commands/$${iot:Connection.Thing.ThingName}/*"
      }
    ]
  })
}

# IoT Rule for data ingestion
resource "aws_iot_topic_rule" "sensor_data" {
  name        = "${replace(var.project_name, "-", "_")}_sensor_data"
  description = "Route sensor data to Timestream"
  enabled     = true
  sql         = "SELECT * FROM 'sensors/+/readings'"
  sql_version = "2016-03-23"

  # Store in Timestream (if using)
  timestream {
    database_name = var.timestream_database
    table_name    = var.timestream_table
    role_arn      = aws_iam_role.iot_timestream.arn

    dimension {
      name  = "sensor_id"
      value = "$${topic(2)}"
    }
  }

  # Error action
  error_action {
    cloudwatch_logs {
      log_group_name = aws_cloudwatch_log_group.iot_errors.name
      role_arn       = aws_iam_role.iot_cloudwatch.arn
    }
  }
}

# CloudWatch Log Group for errors
resource "aws_cloudwatch_log_group" "iot_errors" {
  name              = "/aws/iot/${var.project_name}/errors"
  retention_in_days = 30
}

# IAM Role for IoT to write to Timestream
resource "aws_iam_role" "iot_timestream" {
  name = "${var.project_name}-iot-timestream"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Service = "iot.amazonaws.com"
        }
        Action = "sts:AssumeRole"
      }
    ]
  })
}

# IAM Role for IoT to write to CloudWatch
resource "aws_iam_role" "iot_cloudwatch" {
  name = "${var.project_name}-iot-cloudwatch"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Service = "iot.amazonaws.com"
        }
        Action = "sts:AssumeRole"
      }
    ]
  })
}

data "aws_caller_identity" "current" {}
```

**Dependencies:**
- Terraform 1.0+
- AWS provider

### terraform/variables.tf

**Responsibilities:**
- Define input variables for Terraform
- Provide default values where appropriate

**Public Interface:**
```hcl
variable "project_name" {
  description = "Project name for resource naming"
  type        = string
  default     = "libremonitor"
}

variable "aws_region" {
  description = "AWS region for resources"
  type        = string
  default     = "us-east-1"
}

variable "environment" {
  description = "Environment (dev, staging, prod)"
  type        = string
  default     = "dev"
}

variable "timestream_database" {
  description = "Timestream database name"
  type        = string
  default     = "libremonitor_sensors"
}

variable "timestream_table" {
  description = "Timestream table name"
  type        = string
  default     = "readings"
}

variable "tags" {
  description = "Tags to apply to all resources"
  type        = map(string)
  default = {
    Project     = "LibreMonitor"
    ManagedBy   = "Terraform"
    Environment = "dev"
  }
}
```

**Dependencies:**
- None

### terraform/outputs.tf

**Responsibilities:**
- Define Terraform outputs
- Expose important resource identifiers

**Public Interface:**
```hcl
output "iot_endpoint" {
  description = "AWS IoT Core endpoint"
  value       = data.aws_iot_endpoint.current.endpoint_address
}

output "iot_policy_arn" {
  description = "ARN of the IoT policy for sensors"
  value       = aws_iot_policy.sensor_policy.arn
}

output "iot_thing_type_arn" {
  description = "ARN of the IoT thing type"
  value       = aws_iot_thing_type.sensor.arn
}

output "cloudwatch_log_group" {
  description = "CloudWatch log group for IoT errors"
  value       = aws_cloudwatch_log_group.iot_errors.name
}

data "aws_iot_endpoint" "current" {
  endpoint_type = "iot:Data-ATS"
}
```

**Dependencies:**
- None

### models/anomaly_detection/README.md

**Responsibilities:**
- Placeholder for future ML models
- Document ML integration roadmap

**Public Interface:**
```markdown
# Anomaly Detection Models

This directory is reserved for machine learning models for anomaly detection.

## Current Status

Phase 1 (Implemented):
- Statistical Process Control (SPC) methods
- Z-score outlier detection
- Control chart analysis

## Future Roadmap

Phase 2 (Planned):
- [ ] scikit-learn Isolation Forest
- [ ] One-class SVM for novelty detection
- [ ] LSTM for time-series prediction

## Model Requirements

When adding models:
1. Document training data requirements
2. Include validation evidence
3. Version models with metadata
4. Log predictions to audit trail

## Directory Structure (Future)

```
models/anomaly_detection/
├── isolation_forest/
│   ├── model.pkl
│   ├── metadata.json
│   └── validation_report.md
├── lstm/
│   ├── model.h5
│   ├── metadata.json
│   └── validation_report.md
└── README.md
```
```

**Dependencies:**
- None (documentation file)

## Dependency Contracts (Read-Only)

This task has minimal dependencies as it primarily creates documentation and configuration files that reference other tasks.

### From task-7: CLI Commands

The README documents CLI commands defined in task-7:
```python
libremonitor db init
libremonitor mqtt simulate
libremonitor validate generate
libremonitor report compliance
```

### From all tasks: Project Structure

The README reflects the project structure implemented across all tasks:
```
src/libremonitor/
├── config.py        # Task 1
├── database/        # Task 2
├── models/          # Task 2
├── mqtt/            # Task 3
├── analytics/       # Task 4
├── security/        # Task 5
├── validation/      # Task 6
└── cli.py           # Task 7
```

## Test Expectations

### Unit Tests

Tests should verify:
- [ ] `test_readme_exists`: README.md exists and is not empty
- [ ] `test_readme_has_sections`: README contains Quick Start, CLI Commands, Architecture
- [ ] `test_adr_001_exists`: docs/decisions/001-cloud-provider.md exists
- [ ] `test_adr_002_exists`: docs/decisions/002-database-selection.md exists
- [ ] `test_adr_003_exists`: docs/decisions/003-ml-framework.md exists
- [ ] `test_adr_004_exists`: docs/decisions/004-message-queue.md exists
- [ ] `test_adr_005_exists`: docs/decisions/005-compliance-framework.md exists
- [ ] `test_adr_format`: All ADRs have Status, Context, Decision, Rationale sections
- [ ] `test_terraform_main_valid`: terraform/main.tf is valid HCL
- [ ] `test_terraform_variables_valid`: terraform/variables.tf is valid HCL
- [ ] `test_terraform_outputs_valid`: terraform/outputs.tf is valid HCL
- [ ] `test_terraform_validate`: terraform validate passes
- [ ] `test_ml_readme_exists`: models/anomaly_detection/README.md exists

### Test Data Requirements
- Sample README content for parsing tests
- Sample ADR content for format verification
- Terraform files for HCL validation

### Mocking Requirements
- Terraform validate command should be mocked or run in validation-only mode
- File system operations use actual files (documentation tests)
- No external services need to be mocked
