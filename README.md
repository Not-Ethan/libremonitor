# LibreMonitor

**Open-source manufacturing line monitoring and validation system for regulated environments**

LibreMonitor provides real-time IoT sensor data collection, statistical process control (SPC) analytics, and automated validation documentation generation. Built for medical device manufacturing and other regulated industries requiring FDA 21 CFR Part 11 compliance and GAMP 5 validation protocols.

## The Problem

Manufacturing environments in regulated industries face a complex challenge: monitoring equipment health and process quality while maintaining compliance with strict documentation requirements. Existing solutions are either:

- **Expensive commercial SCADA systems** that lock organizations into proprietary ecosystems
- **DIY solutions** that lack the audit trail and validation features required by regulators
- **Cloud-only platforms** that raise data sovereignty concerns for sensitive manufacturing data

LibreMonitor bridges this gap with an open-source, self-hosted solution that treats compliance as a first-class requirement rather than an afterthought.

## Key Features

### IoT Sensor Data Pipeline
Real-time ingestion of manufacturing sensor data (temperature, humidity, pressure, vibration) via MQTT protocol. Data integrity validation using SHA-256 checksums ensures tamper-evident storage with full traceability.

### Statistical Process Control (SPC) Analytics
- X-bar and R-charts with configurable subgroup sizes
- Western Electric rules for out-of-control detection
- Process capability indices (Cp, Cpk) calculation
- Automated anomaly detection with severity classification

### Validation Protocol Generator
Generates IQ/OQ/PQ (Installation, Operational, Performance Qualification) documentation from system configuration:
- GAMP 5 compliant artifact templates
- Test cases with preconditions, steps, and expected results
- Requirements traceability matrix
- Markdown and JSON output formats

### Audit Trail System
21 CFR Part 11 compliant electronic records:
- Immutable audit logging for all data operations
- Before/after state capture for updates
- User context tracking (user ID, IP address, session)
- Security event logging

### CLI Reporting Tool
Command-line interface for all operations:
- Database initialization and status
- MQTT simulation and data collection
- Validation document generation
- Compliance, sensor health, and audit reports
- JSON/CSV export for enterprise integration

## Tech Stack

| Component | Technology | Rationale |
|-----------|------------|-----------|
| Language | Python 3.11+ | Industry standard for IoT/data systems, strong type hints |
| Database | PostgreSQL + TimescaleDB | Time-series optimized with full SQL support |
| ORM | SQLAlchemy 2.0 | Type-safe database operations with modern async support |
| IoT Protocol | MQTT (paho-mqtt) | Lightweight pub/sub, industry standard for IoT |
| CLI | Click | Composable command-line interfaces |
| Validation | Pydantic | Runtime data validation with JSON Schema generation |
| Container | Docker | Reproducible deployments across environments |

## Installation

### Prerequisites

- Python 3.11 or higher
- PostgreSQL 15+ with TimescaleDB extension
- Docker and Docker Compose (recommended)
- MQTT broker (Mosquitto included in docker-compose)

### Quick Start with Docker

```bash
# Clone the repository
git clone https://github.com/yourusername/libremonitor.git
cd libremonitor

# Copy environment template
cp .env.example .env

# Start PostgreSQL and Mosquitto
docker-compose up -d postgres mosquitto

# Install the package
pip install -e ".[dev]"

# Initialize the database
libremonitor db init

# Verify installation
libremonitor --version
```

### Manual Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"

# Configure environment
cp .env.example .env
# Edit .env with your database and MQTT settings
```

## Usage

### Database Management

```bash
# Initialize database schema
libremonitor db init

# Check connection status
libremonitor db status
```

### MQTT Operations

```bash
# Simulate sensor data (5 sensors, 1-second interval)
libremonitor mqtt simulate --sensors 5 --interval 1.0

# Collect data from MQTT broker
libremonitor mqtt collect --broker localhost:1883 --topic "sensors/+/readings"
```

### Validation Documents

```bash
# Generate Installation Qualification protocol
libremonitor validate generate --type iq --author "Jane Smith" --version 1.0

# Generate Operational Qualification
libremonitor validate generate --type oq --author "Jane Smith" --format json

# Check validation status
libremonitor validate status
```

### Reports

```bash
# Generate compliance report
libremonitor report compliance --format json --output reports/compliance.json

# Sensor health summary
libremonitor report sensor-health

# Audit trail report
libremonitor report audit --start 2024-01-01 --end 2024-12-31 --format csv
```

## Project Structure

```
libremonitor/
├── src/libremonitor/
│   ├── cli.py              # Click CLI entry point
│   ├── config.py           # Pydantic settings management
│   ├── models/             # SQLAlchemy data models
│   │   ├── sensor.py       # Sensor and reading models
│   │   ├── validation.py   # Validation record models
│   │   └── audit.py        # Audit trail models
│   ├── mqtt/
│   │   ├── client.py       # MQTT client wrapper
│   │   └── simulator.py    # Sensor data simulator
│   ├── analytics/
│   │   ├── spc.py          # Statistical process control
│   │   └── anomaly.py      # Anomaly detection logic
│   ├── validation/
│   │   ├── generator.py    # IQ/OQ/PQ document generator
│   │   └── templates/      # Markdown templates
│   ├── security/
│   │   ├── audit.py        # Audit logging
│   │   └── integrity.py    # Data integrity verification
│   └── database/
│       ├── connection.py   # Database session management
│       └── queries.py      # Query functions
├── tests/                  # Test suite
├── terraform/              # AWS IoT Core infrastructure
├── docs/decisions/         # Architecture Decision Records
├── security/               # Access control configurations
├── docker-compose.yml      # Container orchestration
└── Dockerfile              # Production container build
```

## Configuration

LibreMonitor uses environment variables for configuration. Copy `.env.example` to `.env` and customize:

```bash
# Database
DATABASE__HOST=localhost
DATABASE__PORT=5432
DATABASE__NAME=libremonitor
DATABASE__USER=postgres
DATABASE__PASSWORD=your_password

# MQTT
MQTT__BROKER_HOST=localhost
MQTT__BROKER_PORT=1883
MQTT__CLIENT_ID=libremonitor

# Validation
VALIDATION__OUTPUT_DIR=docs/validation
VALIDATION__COMPANY_NAME=YourCompany
VALIDATION__SYSTEM_NAME=Manufacturing Monitor

# Application
DEBUG=false
LOG_LEVEL=INFO
```

## Troubleshooting

### Dependency Issues

**Problem:** `ModuleNotFoundError: No module named 'paho'`
```bash
# Solution: Ensure you're in the virtual environment and reinstall
source venv/bin/activate
pip install -e ".[dev]"
```

**Problem:** `psycopg2` build fails on macOS
```bash
# Solution: Install PostgreSQL headers
brew install postgresql
pip install psycopg2-binary
```

**Problem:** Version conflicts with pydantic
```bash
# Solution: LibreMonitor requires Pydantic v2. Uninstall v1 first
pip uninstall pydantic
pip install pydantic>=2.0.0 pydantic-settings>=2.0.0
```

### Database Connection

**Problem:** `connection refused` to PostgreSQL
```bash
# Check if PostgreSQL is running
docker-compose ps

# Start if not running
docker-compose up -d postgres

# Verify connection settings in .env match docker-compose.yml
# Default: localhost:5432, user: postgres, db: libremonitor
```

**Problem:** `database "libremonitor" does not exist`
```bash
# Create database manually or let docker-compose handle it
docker-compose down -v  # Warning: removes data
docker-compose up -d postgres
# The POSTGRES_DB env var creates it automatically
```

**Problem:** TimescaleDB extension not found
```bash
# Ensure you're using the TimescaleDB image
# docker-compose.yml should use: timescale/timescaledb:latest-pg15
docker-compose pull postgres
docker-compose up -d postgres
```

### MQTT Broker Connection

**Problem:** Cannot connect to MQTT broker
```bash
# Check if Mosquitto is running
docker-compose ps mosquitto

# View broker logs
docker-compose logs mosquitto

# Test connection manually
mosquitto_sub -h localhost -p 1883 -t "test" -v
```

**Problem:** Authentication failed
```bash
# Check if broker requires credentials
# Edit mosquitto/config/mosquitto.conf
# Set: allow_anonymous true (for development only)
docker-compose restart mosquitto
```

### Platform-Specific Issues

**macOS:**
- If using ARM Mac (M1/M2), ensure Docker uses linux/amd64 emulation for PostgreSQL
- Xcode Command Line Tools required: `xcode-select --install`

**Linux:**
- Ensure user is in `docker` group: `sudo usermod -aG docker $USER`
- SELinux may block volume mounts; use `:Z` suffix on volumes

**Windows:**
- Use WSL2 backend for Docker Desktop
- Line endings: configure Git to use LF (`git config core.autocrlf input`)
- Virtual environment activation: `venv\Scripts\activate` (not `source`)

### Port Conflicts

**Problem:** Port 5432 or 1883 already in use
```bash
# Find process using the port
lsof -i :5432
lsof -i :1883

# Option 1: Stop conflicting service
brew services stop postgresql  # if using Homebrew PostgreSQL

# Option 2: Change ports in docker-compose.yml
# Change "5432:5432" to "5433:5432"
# Update DATABASE__PORT=5433 in .env
```

### Common Error Messages

| Error | Cause | Solution |
|-------|-------|----------|
| `FATAL: password authentication failed` | Wrong DB password | Check `DATABASE__PASSWORD` in `.env` matches `POSTGRES_PASSWORD` in docker-compose |
| `Connection refused (os error 111)` | Service not running | Start services: `docker-compose up -d` |
| `No module named 'libremonitor'` | Package not installed | Run: `pip install -e .` |
| `PermissionError: [Errno 13]` | File permission issue | Check volume mount permissions or run as correct user |
| `MQTT Error: The connection was lost` | Broker restarted/unavailable | Check Mosquitto status, ensure keepalive settings |

### Getting Help

1. Check the [Architecture Decision Records](docs/decisions/) for design rationale
2. Enable debug mode: `DEBUG=true LOG_LEVEL=DEBUG`
3. View container logs: `docker-compose logs -f`

## Development

### Running Tests

```bash
# Run all tests with coverage
pytest tests/ -v --cov=src/libremonitor

# Run specific test file
pytest tests/test_analytics.py -v
```

### Code Quality

```bash
# Format code
black src tests

# Lint
ruff check src tests

# Type checking
mypy src
```

### Docker Development

```bash
# Start all services (dev mode with source mounted)
docker-compose --profile dev up -d

# View logs
docker-compose logs -f libremonitor-dev

# Rebuild after code changes
docker-compose build libremonitor-dev
```

## Architecture Decisions

Key architectural decisions are documented in `docs/decisions/`:

- **001-cloud-provider.md** - AWS vs Azure for IoT Core
- **002-database-selection.md** - PostgreSQL + TimescaleDB rationale
- **003-ml-framework.md** - Statistical SPC vs ML approaches
- **004-message-queue.md** - MQTT vs Kafka selection
- **005-compliance-framework.md** - GAMP 5 validation approach

## License

MIT License - See [LICENSE](LICENSE) for details.

---

Built for regulated manufacturing environments where compliance and data integrity are non-negotiable.
