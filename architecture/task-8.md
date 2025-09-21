# Task 8: Docker and CI/CD Setup

## System Overview

Task 8 implements the containerization and continuous integration infrastructure for LibreMonitor, providing a multi-stage Dockerfile for production deployment, docker-compose configuration for the full application stack, and GitHub Actions CI/CD pipelines for automated testing and validation. The containerized deployment ensures reproducible builds across environments, while the CI pipeline enforces code quality through linting, type checking, and comprehensive test execution with coverage reporting.

## Files to Implement

### Dockerfile

**Responsibilities:**
- Multi-stage build for minimal production image
- Install Python dependencies from pyproject.toml
- Copy application code
- Configure non-root user for security
- Set up healthcheck

**Public Interface:**
```dockerfile
# Build stage
FROM python:3.11-slim AS builder

WORKDIR /app

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency files
COPY pyproject.toml .
COPY src/ src/

# Install dependencies
RUN pip install --no-cache-dir build && \
    pip install --no-cache-dir .

# Production stage
FROM python:3.11-slim AS production

WORKDIR /app

# Create non-root user
RUN useradd --create-home --shell /bin/bash appuser

# Copy installed packages from builder
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin/libremonitor /usr/local/bin/libremonitor

# Copy application code
COPY --chown=appuser:appuser src/ src/
COPY --chown=appuser:appuser security/ security/

# Switch to non-root user
USER appuser

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Healthcheck
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD libremonitor db status || exit 1

# Default command
CMD ["libremonitor", "--help"]
```

**Dependencies:**
- Python 3.11 base image
- pyproject.toml for dependency installation

**Example Usage:**
```bash
# Build image
docker build -t libremonitor:latest .

# Run container
docker run --rm libremonitor:latest libremonitor --version

# Run with environment
docker run --rm \
  -e DATABASE__HOST=postgres \
  -e DATABASE__PASSWORD=secret \
  libremonitor:latest libremonitor db status
```

### docker-compose.yml

**Responsibilities:**
- Define PostgreSQL + TimescaleDB service
- Define MQTT broker service (Mosquitto)
- Define LibreMonitor application service
- Configure networking between services
- Set up volumes for data persistence
- Provide development and production profiles

**Public Interface:**
```yaml
version: "3.8"

services:
  postgres:
    image: timescale/timescaledb:latest-pg15
    environment:
      POSTGRES_DB: libremonitor
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:-postgres}
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5
    networks:
      - libremonitor

  mosquitto:
    image: eclipse-mosquitto:2
    ports:
      - "1883:1883"
      - "9001:9001"
    volumes:
      - ./mosquitto/config:/mosquitto/config:ro
      - mosquitto_data:/mosquitto/data
      - mosquitto_log:/mosquitto/log
    healthcheck:
      test: ["CMD", "mosquitto_sub", "-t", "$$SYS/#", "-C", "1", "-i", "healthcheck", "-W", "3"]
      interval: 10s
      timeout: 5s
      retries: 3
    networks:
      - libremonitor

  libremonitor:
    build:
      context: .
      dockerfile: Dockerfile
    depends_on:
      postgres:
        condition: service_healthy
      mosquitto:
        condition: service_healthy
    environment:
      DATABASE__HOST: postgres
      DATABASE__PORT: 5432
      DATABASE__NAME: libremonitor
      DATABASE__USER: postgres
      DATABASE__PASSWORD: ${POSTGRES_PASSWORD:-postgres}
      MQTT__BROKER_HOST: mosquitto
      MQTT__BROKER_PORT: 1883
    volumes:
      - validation_docs:/app/docs/validation
    networks:
      - libremonitor
    profiles:
      - full

  # Development service with source mounted
  libremonitor-dev:
    build:
      context: .
      dockerfile: Dockerfile
      target: builder
    depends_on:
      postgres:
        condition: service_healthy
      mosquitto:
        condition: service_healthy
    environment:
      DATABASE__HOST: postgres
      DATABASE__PORT: 5432
      DATABASE__NAME: libremonitor
      DATABASE__USER: postgres
      DATABASE__PASSWORD: ${POSTGRES_PASSWORD:-postgres}
      MQTT__BROKER_HOST: mosquitto
      MQTT__BROKER_PORT: 1883
      DEBUG: "true"
    volumes:
      - ./src:/app/src:ro
      - ./tests:/app/tests:ro
      - validation_docs:/app/docs/validation
    networks:
      - libremonitor
    profiles:
      - dev

volumes:
  postgres_data:
  mosquitto_data:
  mosquitto_log:
  validation_docs:

networks:
  libremonitor:
    driver: bridge
```

**Dependencies:**
- Docker and Docker Compose
- TimescaleDB image
- Eclipse Mosquitto image

**Example Usage:**
```bash
# Start database and broker only
docker-compose up -d postgres mosquitto

# Start full stack
docker-compose --profile full up -d

# Start development environment
docker-compose --profile dev up -d

# View logs
docker-compose logs -f libremonitor

# Stop all services
docker-compose down
```

### mosquitto/config/mosquitto.conf

**Responsibilities:**
- Configure Mosquitto MQTT broker
- Enable anonymous connections for development
- Configure logging

**Public Interface:**
```conf
# Mosquitto Configuration for LibreMonitor Development

# Listener on standard MQTT port
listener 1883

# WebSocket listener
listener 9001
protocol websockets

# Allow anonymous connections (development only)
allow_anonymous true

# Logging
log_dest stdout
log_type all
log_timestamp true

# Persistence
persistence true
persistence_location /mosquitto/data/

# Message retention
max_queued_messages 1000
max_packet_size 1048576
```

**Dependencies:**
- None

### .github/workflows/ci.yml

**Responsibilities:**
- Run on push and pull requests
- Set up Python environment
- Install dependencies
- Run linting (black, ruff)
- Run type checking (mypy)
- Run tests with coverage
- Upload coverage reports
- Build Docker image

**Public Interface:**
```yaml
name: CI

on:
  push:
    branches: [main, master]
  pull_request:
    branches: [main, master]

env:
  PYTHON_VERSION: "3.11"

jobs:
  lint:
    name: Lint
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: ${{ env.PYTHON_VERSION }}

      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install ".[dev]"

      - name: Run black
        run: black --check src tests

      - name: Run ruff
        run: ruff check src tests

  typecheck:
    name: Type Check
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: ${{ env.PYTHON_VERSION }}

      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install ".[dev]"

      - name: Run mypy
        run: mypy src

  test:
    name: Test
    runs-on: ubuntu-latest
    services:
      postgres:
        image: timescale/timescaledb:latest-pg15
        env:
          POSTGRES_DB: libremonitor_test
          POSTGRES_USER: postgres
          POSTGRES_PASSWORD: postgres
        ports:
          - 5432:5432
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5

    steps:
      - uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: ${{ env.PYTHON_VERSION }}

      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install ".[dev]"

      - name: Run tests with coverage
        run: |
          pytest tests/ -v --cov=src/libremonitor --cov-report=xml --cov-report=term-missing
        env:
          DATABASE__HOST: localhost
          DATABASE__PORT: 5432
          DATABASE__NAME: libremonitor_test
          DATABASE__USER: postgres
          DATABASE__PASSWORD: postgres

      - name: Upload coverage to Codecov
        uses: codecov/codecov-action@v4
        with:
          files: coverage.xml
          fail_ci_if_error: false

  docker:
    name: Docker Build
    runs-on: ubuntu-latest
    needs: [lint, typecheck, test]
    steps:
      - uses: actions/checkout@v4

      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@v3

      - name: Build Docker image
        uses: docker/build-push-action@v5
        with:
          context: .
          push: false
          tags: libremonitor:latest
          cache-from: type=gha
          cache-to: type=gha,mode=max
```

**Dependencies:**
- GitHub Actions
- PostgreSQL service container
- Docker Buildx

**Example Usage:**
```bash
# CI runs automatically on push/PR
# Manual trigger via GitHub UI or:
gh workflow run ci.yml
```

## Dependency Contracts (Read-Only)

These interfaces are imported but NOT implemented by this task:

### From task-1: pyproject.toml

```toml
[project]
name = "libremonitor"
version = "0.1.0"

[project.optional-dependencies]
dev = [
    "pytest>=7.0.0",
    "pytest-cov>=4.0.0",
    "black>=23.0.0",
    "ruff>=0.1.0",
    "mypy>=1.0.0",
]

[project.scripts]
libremonitor = "libremonitor.cli:main"
```

### From task-7: src/libremonitor/cli.py

```python
@click.group()
def main() -> None:
    """LibreMonitor CLI entry point."""
    ...

@main.group()
def db() -> None: ...

@db.command()
def status() -> None:
    """Show database connection status (used for healthcheck)."""
    ...
```

## Test Expectations

### Unit Tests

Tests should verify:
- [ ] `test_dockerfile_builds`: Dockerfile builds without errors
- [ ] `test_dockerfile_healthcheck`: Healthcheck command returns correct status
- [ ] `test_dockerfile_non_root`: Container runs as non-root user
- [ ] `test_compose_postgres_starts`: docker-compose up postgres starts successfully
- [ ] `test_compose_postgres_healthcheck`: PostgreSQL healthcheck passes
- [ ] `test_compose_mosquitto_starts`: docker-compose up mosquitto starts successfully
- [ ] `test_compose_mosquitto_healthcheck`: Mosquitto healthcheck passes
- [ ] `test_compose_network`: Services can communicate on libremonitor network
- [ ] `test_compose_volumes`: Volume mounts are configured correctly
- [ ] `test_ci_lint_job`: Lint job runs black and ruff
- [ ] `test_ci_typecheck_job`: Typecheck job runs mypy
- [ ] `test_ci_test_job`: Test job runs pytest with coverage
- [ ] `test_ci_docker_job`: Docker job builds image after other jobs pass
- [ ] `test_mosquitto_config`: Mosquitto config is valid

### Test Data Requirements
- Sample Dockerfile for parsing tests
- Sample docker-compose.yml for validation
- Sample GitHub Actions workflow for validation

### Mocking Requirements
- Docker commands should be mocked for unit tests
- docker-compose commands should be mocked
- GitHub Actions are tested via workflow syntax validation
- Integration tests require actual Docker environment (separate CI job)

### Integration Test Expectations

For actual Docker testing (separate from unit tests):
- [ ] `test_full_stack_integration`: Full docker-compose stack starts and services communicate
- [ ] `test_libremonitor_db_init`: libremonitor db init works in container
- [ ] `test_libremonitor_mqtt_connect`: MQTT client connects to Mosquitto
- [ ] `test_data_persistence`: Data persists across container restarts
