# LibreMonitor Technical Specification

## Tech Stack

| Layer | Technology | Version |
|-------|------------|---------|
| Language | Python | 3.11+ |
| Database | PostgreSQL + TimescaleDB | 15+ |
| ORM | SQLAlchemy | 2.0+ |
| IoT Protocol | MQTT (paho-mqtt) | 1.6+ |
| Testing | pytest | 7.0+ |
| CLI Framework | Click | 8.0+ |
| Data Validation | Pydantic | 2.0+ |

## Features

### 1. IoT Sensor Data Pipeline
- MQTT client for real-time sensor data ingestion
- Simulated sensor data generator for temperature, humidity, pressure, vibration
- Data integrity validation with checksums
- Time-series storage with full traceability

### 2. Validation Protocol Generator
- IQ/OQ/PQ document generation from system configuration
- GAMP 5 compliant artifact templates
- Audit trail generation for all validation activities
- Evidence template output (Markdown/JSON)

### 3. Anomaly Detection Engine
- Statistical Process Control (SPC) analytics
- Control chart calculations (X-bar, R-charts)
- Out-of-specification detection with configurable limits
- Trend analysis with audit logging

### 4. Cybersecurity Framework
- Access control audit logging
- Data integrity verification (hash validation)
- Security event logging
- Vulnerability assessment checklist generation

### 5. CLI Reporting Tool
- Validation status reports
- Sensor health summaries
- Compliance metrics output
- JSON/CSV export for enterprise integration

## File/Folder Structure

```
libremonitor/
├── src/
│   └── libremonitor/
│       ├── __init__.py
│       ├── cli.py                    # Click CLI entry point
│       ├── config.py                 # Configuration management
│       ├── models/
│       │   ├── __init__.py
│       │   ├── sensor.py             # Sensor data models
│       │   ├── validation.py         # Validation record models
│       │   └── audit.py              # Audit trail models
│       ├── mqtt/
│       │   ├── __init__.py
│       │   ├── client.py             # MQTT client wrapper
│       │   └── simulator.py          # Sensor data simulator
│       ├── analytics/
│       │   ├── __init__.py
│       │   ├── spc.py                # Statistical process control
│       │   └── anomaly.py            # Anomaly detection logic
│       ├── validation/
│       │   ├── __init__.py
│       │   ├── generator.py          # IQ/OQ/PQ generator
│       │   └── templates/            # Document templates
│       ├── security/
│       │   ├── __init__.py
│       │   ├── audit.py              # Audit logging
│       │   └── integrity.py          # Data integrity checks
│       └── database/
│           ├── __init__.py
│           ├── connection.py         # Database connection
│           └── queries.py            # SQL query functions
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_mqtt.py
│   ├── test_analytics.py
│   ├── test_validation.py
│   └── test_security.py
├── models/
│   └── anomaly_detection/            # ML model scaffolding (Tier 2)
│       └── README.md
├── security/
│   ├── access_control.yml            # Access control config
│   └── audit_config.yml              # Audit logging config
├── terraform/
│   ├── main.tf                       # AWS IoT Core config
│   ├── variables.tf
│   └── outputs.tf
├── docs/
│   └── decisions/
│       ├── 001-cloud-provider.md     # AWS vs Azure decision
│       ├── 002-database-selection.md # PostgreSQL vs time-series DB
│       ├── 003-ml-framework.md       # Statistical SPC vs ML
│       ├── 004-message-queue.md      # MQTT vs Kafka
│       └── 005-compliance-framework.md # GAMP 5 approach
├── .github/
│   └── workflows/
│       └── ci.yml                    # CI/CD pipeline
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
├── README.md
└── .env.example
```

## Dependencies

### Production
```
paho-mqtt>=1.6.0
sqlalchemy>=2.0.0
psycopg2-binary>=2.9.0
click>=8.0.0
pydantic>=2.0.0
python-dotenv>=1.0.0
```

### Development
```
pytest>=7.0.0
pytest-cov>=4.0.0
pytest-asyncio>=0.21.0
black>=23.0.0
ruff>=0.1.0
mypy>=1.0.0
```

## How to Run

### Local Development

1. Clone and install dependencies:
```bash
pip install -e ".[dev]"
```

2. Start PostgreSQL with TimescaleDB:
```bash
docker-compose up -d postgres
```

3. Initialize the database:
```bash
libremonitor db init
```

4. Start the MQTT sensor simulator:
```bash
libremonitor mqtt simulate --sensors 5
```

5. Run the data collector:
```bash
libremonitor collect --broker localhost:1883
```

6. Generate validation documents:
```bash
libremonitor validate generate --type iq --output docs/validation/
```

7. View compliance reports:
```bash
libremonitor report compliance --format json
```

### Docker Deployment

```bash
docker-compose up -d
```

### Running Tests

```bash
pytest tests/ -v --cov=src/libremonitor
```
