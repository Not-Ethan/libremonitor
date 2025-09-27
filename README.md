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
+-------------------+     +-------------------+     +-------------------+
|   MQTT Broker     |---->|   LibreMonitor    |---->|   PostgreSQL +    |
|   (Mosquitto)     |     |   Data Collector  |     |   TimescaleDB     |
+-------------------+     +-------------------+     +-------------------+
                                  |
                       +----------+-----------+
                       |                      |
                 +-----v------+        +------v-----+
                 |    SPC     |        | Validation |
                 | Analytics  |        | Generator  |
                 +------------+        +------------+
```

### Project Structure

```
src/libremonitor/
├── config.py        # Configuration management
├── database/        # Database connection and queries
├── models/          # SQLAlchemy data models
├── mqtt/            # MQTT client and simulator
├── analytics/       # SPC and anomaly detection
├── security/        # Audit logging and integrity
├── validation/      # IQ/OQ/PQ document generator
└── cli.py           # Click CLI entry point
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

## Deployment

### Local Development

1. Start PostgreSQL with TimescaleDB:
```bash
docker-compose up -d postgres
```

2. Initialize the database:
```bash
libremonitor db init
```

3. Start the MQTT sensor simulator:
```bash
libremonitor mqtt simulate --sensors 5
```

4. Run the data collector:
```bash
libremonitor mqtt collect --broker localhost:1883
```

### AWS IoT Core Deployment

See `terraform/` directory for AWS IoT Core infrastructure templates:
- `main.tf` - IoT Core resources, policies, and rules
- `variables.tf` - Configurable parameters
- `outputs.tf` - Endpoint and ARN outputs

## License

MIT License - See LICENSE file for details.
