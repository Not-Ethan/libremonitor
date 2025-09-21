# Task 7: CLI Implementation

## System Overview

Task 7 implements the Click-based command-line interface for LibreMonitor, providing commands for database initialization, MQTT simulation and data collection, validation document generation, and compliance reporting. The CLI serves as the primary user interface for operating the system, enabling operators to monitor sensors, engineers to generate validation documents, and auditors to extract compliance reports. All commands support JSON/CSV output for integration with enterprise quality systems.

## Files to Implement

### src/libremonitor/cli.py

**Responsibilities:**
- Define main CLI entry point using Click
- Implement database subcommands (init, status)
- Implement MQTT subcommands (simulate, collect)
- Implement validation subcommands (generate, status)
- Implement reporting subcommands (compliance, sensor-health)
- Support multiple output formats (table, JSON, CSV)
- Provide helpful error messages and progress indicators

**Public Interface:**
```python
import click
from typing import Optional
from pathlib import Path

@click.group()
@click.version_option()
@click.option("--debug/--no-debug", default=False, help="Enable debug output")
@click.pass_context
def main(ctx: click.Context, debug: bool) -> None:
    """LibreMonitor - Manufacturing line monitoring and validation system.

    A tool for IoT sensor data collection, SPC analytics, and CSV documentation
    generation for regulated medical device manufacturing environments.
    """
    ...

# ============== Database Commands ==============

@main.group()
def db() -> None:
    """Database management commands."""
    ...

@db.command()
@click.option("--drop-existing", is_flag=True, help="Drop existing tables before init")
def init(drop_existing: bool) -> None:
    """Initialize the database schema.

    Creates all tables and configures TimescaleDB hypertables.
    """
    ...

@db.command()
def status() -> None:
    """Show database connection status."""
    ...

# ============== MQTT Commands ==============

@main.group()
def mqtt() -> None:
    """MQTT and sensor data commands."""
    ...

@mqtt.command()
@click.option("--sensors", "-n", default=5, help="Number of sensors to simulate")
@click.option("--interval", "-i", default=1.0, help="Publish interval in seconds")
@click.option("--duration", "-d", default=None, type=float, help="Duration in seconds (default: infinite)")
def simulate(sensors: int, interval: float, duration: Optional[float]) -> None:
    """Simulate sensor data publishing.

    Generates realistic sensor readings for temperature, humidity,
    pressure, and vibration sensors.
    """
    ...

@mqtt.command()
@click.option("--broker", "-b", default="localhost:1883", help="MQTT broker address")
@click.option("--topic", "-t", default="sensors/+/readings", help="Topic pattern to subscribe")
def collect(broker: str, topic: str) -> None:
    """Collect sensor data from MQTT broker.

    Subscribes to sensor topics and stores validated readings to database.
    """
    ...

# ============== Validation Commands ==============

@main.group()
def validate() -> None:
    """Validation protocol commands."""
    ...

@validate.command()
@click.option("--type", "-t", "validation_type",
              type=click.Choice(["iq", "oq", "pq"]),
              required=True, help="Validation type")
@click.option("--version", "-v", default="1.0", help="Document version")
@click.option("--output", "-o", type=click.Path(), help="Output directory")
@click.option("--format", "-f", "output_format",
              type=click.Choice(["markdown", "json"]),
              default="markdown", help="Output format")
@click.option("--author", "-a", required=True, help="Document author")
def generate(
    validation_type: str,
    version: str,
    output: Optional[str],
    output_format: str,
    author: str
) -> None:
    """Generate validation protocol documents.

    Creates IQ/OQ/PQ documents with test cases and traceability matrices.
    """
    ...

@validate.command()
@click.option("--type", "-t", "validation_type",
              type=click.Choice(["iq", "oq", "pq", "all"]),
              default="all", help="Validation type filter")
def status(validation_type: str) -> None:
    """Show validation protocol status."""
    ...

# ============== Report Commands ==============

@main.group()
def report() -> None:
    """Reporting and analytics commands."""
    ...

@report.command()
@click.option("--format", "-f", "output_format",
              type=click.Choice(["table", "json", "csv"]),
              default="table", help="Output format")
@click.option("--output", "-o", type=click.Path(), help="Output file path")
def compliance(output_format: str, output: Optional[str]) -> None:
    """Generate compliance status report.

    Shows validation status, audit trail summary, and security metrics.
    """
    ...

@report.command("sensor-health")
@click.option("--sensor-id", "-s", help="Filter by sensor ID")
@click.option("--format", "-f", "output_format",
              type=click.Choice(["table", "json", "csv"]),
              default="table", help="Output format")
@click.option("--output", "-o", type=click.Path(), help="Output file path")
def sensor_health(
    sensor_id: Optional[str],
    output_format: str,
    output: Optional[str]
) -> None:
    """Generate sensor health summary report.

    Shows sensor status, reading counts, and anomaly statistics.
    """
    ...

@report.command()
@click.option("--start", "-s", type=click.DateTime(), help="Start date")
@click.option("--end", "-e", type=click.DateTime(), help="End date")
@click.option("--action", "-a", help="Filter by action type")
@click.option("--format", "-f", "output_format",
              type=click.Choice(["table", "json", "csv"]),
              default="table", help="Output format")
@click.option("--output", "-o", type=click.Path(), help="Output file path")
def audit(
    start: Optional[datetime],
    end: Optional[datetime],
    action: Optional[str],
    output_format: str,
    output: Optional[str]
) -> None:
    """Generate audit trail report.

    Shows audit entries with filtering options.
    """
    ...

# ============== Utility Functions ==============

def output_table(data: list, headers: list) -> None:
    """Output data as formatted table."""
    ...

def output_json(data: Any, file_path: Optional[Path] = None) -> None:
    """Output data as JSON."""
    ...

def output_csv(data: list, headers: list, file_path: Optional[Path] = None) -> None:
    """Output data as CSV."""
    ...

def parse_broker_address(broker: str) -> tuple[str, int]:
    """Parse broker address string into host and port."""
    ...

# Entry point
if __name__ == "__main__":
    main()
```

**Dependencies:**
- click (external package)
- libremonitor.config (get_settings)
- libremonitor.database (init_db, get_session, queries)
- libremonitor.mqtt (MQTTClient, SensorSimulator)
- libremonitor.analytics (SPCCalculator, AnomalyDetector)
- libremonitor.validation (IQGenerator, OQGenerator, PQGenerator)
- libremonitor.security (AuditLogger, audit_context)

**Example Usage:**
```bash
# Initialize database
libremonitor db init

# Start sensor simulation
libremonitor mqtt simulate --sensors 5 --interval 2.0

# Collect sensor data
libremonitor mqtt collect --broker localhost:1883

# Generate IQ document
libremonitor validate generate --type iq --version 1.0 --author "John Smith"

# View compliance report
libremonitor report compliance --format json

# View sensor health
libremonitor report sensor-health --format table

# Export audit trail
libremonitor report audit --start 2024-01-01 --format csv --output audit.csv
```

## Dependency Contracts (Read-Only)

These interfaces are imported but NOT implemented by this task:

### From task-1: src/libremonitor/config.py

```python
class Settings(BaseSettings):
    database: DatabaseSettings
    mqtt: MQTTSettings
    validation: ValidationSettings
    debug: bool
    log_level: str

def get_settings() -> Settings: ...
```

### From task-2: src/libremonitor/database/connection.py

```python
def init_db() -> None: ...

@contextmanager
def get_session() -> Generator[Session, None, None]: ...
```

### From task-2: src/libremonitor/database/queries.py

```python
class SensorQueries:
    @staticmethod
    def get_all_sensors(session: Session) -> List[Sensor]: ...
    @staticmethod
    def get_readings_by_time_range(...) -> List[SensorReading]: ...

class ValidationQueries:
    @staticmethod
    def get_validation_by_type(session: Session, validation_type: str) -> List[ValidationRecord]: ...
    @staticmethod
    def get_latest_validation(session: Session, validation_type: str) -> Optional[ValidationRecord]: ...

class AuditQueries:
    @staticmethod
    def get_audit_entries_by_time_range(...) -> List[AuditEntry]: ...
    @staticmethod
    def get_audit_entries_by_action(session: Session, action: str) -> List[AuditEntry]: ...
```

### From task-3: src/libremonitor/mqtt/client.py

```python
class MQTTConfig:
    broker_host: str
    broker_port: int
    ...

class MQTTClient:
    def __init__(self, config: MQTTConfig) -> None: ...
    def connect(self) -> bool: ...
    def subscribe(self, topic: str) -> None: ...
    def on_message(self, callback: Callable[[str, bytes], None]) -> None: ...
    def start_loop(self) -> None: ...
    def stop_loop(self) -> None: ...
```

### From task-3: src/libremonitor/mqtt/simulator.py

```python
class SimulatorConfig:
    num_sensors: int
    publish_interval: float

class SensorSimulator:
    def __init__(self, config: SimulatorConfig) -> None: ...
    def start(self) -> None: ...
    def stop(self) -> None: ...
```

### From task-4: src/libremonitor/analytics/spc.py

```python
class SPCCalculator:
    def __init__(self, subgroup_size: int = 5) -> None: ...
    def build_xbar_chart(self, values: List[float], timestamps: List[datetime]) -> ControlChart: ...
```

### From task-4: src/libremonitor/analytics/anomaly.py

```python
class AnomalyDetector:
    def __init__(self, z_threshold: float = 3.0) -> None: ...
    def detect_outlier(self, value: float, historical_values: List[float]) -> AnomalyResult: ...
```

### From task-5: src/libremonitor/security/audit.py

```python
@contextmanager
def audit_context(user_id: str, ip_address: Optional[str] = None): ...

class AuditLogger:
    def log(self, action: AuditAction, entity_type: str, entity_id: str, ...) -> AuditEntry: ...
```

### From task-6: src/libremonitor/validation/generator.py

```python
class IQGenerator(ValidationGenerator):
    def __init__(self, system_name: str, company_name: str, output_dir: str = "docs/validation") -> None: ...
    def generate(self, validation_type: ValidationType, version: str, created_by: str) -> ValidationDocument: ...
    def save(self, document: ValidationDocument, format: OutputFormat = OutputFormat.MARKDOWN) -> Path: ...

class OQGenerator(ValidationGenerator): ...
class PQGenerator(ValidationGenerator): ...
```

## Test Expectations

### Unit Tests

Tests should verify:
- [ ] `test_main_help`: main --help shows usage information
- [ ] `test_main_version`: main --version shows version number
- [ ] `test_db_init_command`: db init creates database schema (mocked)
- [ ] `test_db_init_drop_existing`: db init --drop-existing drops tables first
- [ ] `test_db_status_command`: db status shows connection info
- [ ] `test_mqtt_simulate_command`: mqtt simulate starts simulator (mocked)
- [ ] `test_mqtt_simulate_options`: mqtt simulate accepts sensors, interval, duration
- [ ] `test_mqtt_collect_command`: mqtt collect starts collection (mocked)
- [ ] `test_mqtt_collect_broker_option`: mqtt collect --broker parses host:port
- [ ] `test_validate_generate_iq`: validate generate --type iq creates IQ doc
- [ ] `test_validate_generate_oq`: validate generate --type oq creates OQ doc
- [ ] `test_validate_generate_pq`: validate generate --type pq creates PQ doc
- [ ] `test_validate_generate_output`: validate generate --output saves to directory
- [ ] `test_validate_generate_format`: validate generate --format json outputs JSON
- [ ] `test_validate_status_command`: validate status shows validation records
- [ ] `test_report_compliance_table`: report compliance outputs table format
- [ ] `test_report_compliance_json`: report compliance --format json outputs JSON
- [ ] `test_report_compliance_csv`: report compliance --format csv outputs CSV
- [ ] `test_report_sensor_health`: report sensor-health shows sensor stats
- [ ] `test_report_sensor_health_filter`: report sensor-health --sensor-id filters
- [ ] `test_report_audit_command`: report audit shows audit entries
- [ ] `test_report_audit_date_filter`: report audit --start --end filters by date
- [ ] `test_report_audit_action_filter`: report audit --action filters by action
- [ ] `test_output_table_formatting`: output_table() produces aligned columns
- [ ] `test_output_json_to_stdout`: output_json() writes to stdout when no file
- [ ] `test_output_json_to_file`: output_json() writes to file when path given
- [ ] `test_output_csv_headers`: output_csv() includes headers
- [ ] `test_parse_broker_address`: parse_broker_address() extracts host and port
- [ ] `test_parse_broker_address_default_port`: parse_broker_address() defaults to 1883

### Test Data Requirements
- Click test runner (CliRunner) for CLI testing
- Mock database session with sample data
- Mock MQTT client and simulator
- Sample sensor data for reports
- Sample validation records for status display
- Sample audit entries for audit report

### Mocking Requirements
- Database connection (init_db, get_session) should be mocked
- MQTT client and simulator should be mocked (no actual connections)
- Validation generators should be mocked
- Audit logger should be mocked
- Use Click's CliRunner for isolated command testing
- File output should use temporary directories
