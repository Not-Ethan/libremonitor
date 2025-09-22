"""IQ/OQ/PQ Validation Protocol Generator.

This module generates GAMP 5 compliant validation documents including
Installation Qualification (IQ), Operational Qualification (OQ), and
Performance Qualification (PQ) protocols.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
from pathlib import Path
import json

from libremonitor.models.validation import ValidationType, ValidationStatus


class OutputFormat(Enum):
    """Document output format."""
    MARKDOWN = "markdown"
    JSON = "json"


@dataclass
class TestCase:
    """Individual test case within a validation protocol."""
    id: str
    name: str
    description: str
    preconditions: List[str]
    steps: List[str]
    expected_results: List[str]
    actual_results: Optional[List[str]] = None
    status: str = "pending"  # pending, passed, failed
    executed_by: Optional[str] = None
    executed_at: Optional[datetime] = None
    evidence_ref: Optional[str] = None


@dataclass
class RequirementTrace:
    """Traceability link between requirement and test case."""
    requirement_id: str
    requirement_text: str
    test_case_ids: List[str]


@dataclass
class ValidationDocument:
    """Complete validation protocol document."""
    validation_type: ValidationType
    version: str
    title: str
    system_name: str
    company_name: str
    created_at: datetime
    created_by: str
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    description: str = ""
    scope: str = ""
    test_cases: List[TestCase] = field(default_factory=list)
    traceability: List[RequirementTrace] = field(default_factory=list)

    def to_markdown(self) -> str:
        """Render document as Markdown."""
        from libremonitor.validation.templates import get_template

        # Get the appropriate header template
        template_name = f"{self.validation_type.value}_header"
        header_template = get_template(template_name)

        # Simple template substitution
        status = self.calculate_status()
        header = header_template.replace("{{ system_name }}", self.system_name)
        header = header.replace("{{ version }}", self.version)
        header = header.replace("{{ company_name }}", self.company_name)
        header = header.replace("{{ created_at }}", self.created_at.isoformat())
        header = header.replace("{{ created_by }}", self.created_by)
        header = header.replace("{{ status }}", status.value)
        header = header.replace("{{ scope }}", self.scope or "All system components")

        # Build test cases section
        test_case_md = "\n\n## Test Cases\n"
        test_case_template = get_template("test_case")

        for tc in self.test_cases:
            tc_md = test_case_template.replace("{{ id }}", tc.id)
            tc_md = tc_md.replace("{{ name }}", tc.name)
            tc_md = tc_md.replace("{{ description }}", tc.description)

            # Handle preconditions
            preconds_md = ""
            if tc.preconditions:
                for p in tc.preconditions:
                    preconds_md += f"- {p}\n"
            tc_md = self._replace_for_loop(tc_md, "preconditions", tc.preconditions)

            # Handle steps
            tc_md = self._replace_for_loop_indexed(tc_md, "steps", tc.steps)

            # Handle expected results
            tc_md = self._replace_for_loop(tc_md, "expected_results", tc.expected_results)

            # Handle actual results
            tc_md = self._replace_for_loop(tc_md, "actual_results", tc.actual_results or [])

            tc_md = tc_md.replace("{{ status }}", tc.status)
            tc_md = tc_md.replace("{{ executed_by }}", tc.executed_by or "N/A")
            tc_md = tc_md.replace("{{ executed_at }}",
                                  tc.executed_at.isoformat() if tc.executed_at else "N/A")
            tc_md = tc_md.replace("{{ evidence_ref }}", tc.evidence_ref or "N/A")

            test_case_md += "\n" + tc_md

        # Build traceability matrix
        trace_md = "\n\n## Traceability Matrix\n\n"
        trace_md += "| Requirement ID | Requirement | Test Cases |\n"
        trace_md += "|----------------|-------------|------------|\n"
        for trace in self.traceability:
            test_ids = ", ".join(trace.test_case_ids)
            trace_md += f"| {trace.requirement_id} | {trace.requirement_text} | {test_ids} |\n"

        # Approval section
        approval_md = "\n\n## Approval\n\n"
        approval_md += "| Role | Name | Signature | Date |\n"
        approval_md += "|------|------|-----------|------|\n"
        approval_md += f"| Author | {self.created_by} | __________ | {self.created_at.strftime('%Y-%m-%d')} |\n"
        if self.approved_by:
            approval_md += f"| Approver | {self.approved_by} | __________ | {self.approved_at.strftime('%Y-%m-%d') if self.approved_at else 'N/A'} |\n"
        else:
            approval_md += "| Approver | __________ | __________ | __________ |\n"

        return header + test_case_md + trace_md + approval_md

    def _replace_for_loop(self, template: str, var_name: str, items: List[str]) -> str:
        """Replace Jinja-style for loops with actual content."""
        import re
        pattern = r'\{%\s*for\s+\w+\s+in\s+' + var_name + r'\s*%\}\s*-\s*\{\{\s*\w+\s*\}\}\s*\{%\s*endfor\s*%\}'
        replacement = ""
        for item in items:
            replacement += f"- {item}\n"
        return re.sub(pattern, replacement.strip(), template)

    def _replace_for_loop_indexed(self, template: str, var_name: str, items: List[str]) -> str:
        """Replace Jinja-style indexed for loops with actual content."""
        import re
        pattern = r'\{%\s*for\s+\w+\s+in\s+' + var_name + r'\s*%\}\s*\{\{\s*loop\.index\s*\}\}\.\s*\{\{\s*\w+\s*\}\}\s*\{%\s*endfor\s*%\}'
        replacement = ""
        for idx, item in enumerate(items, 1):
            replacement += f"{idx}. {item}\n"
        return re.sub(pattern, replacement.strip(), template)

    def to_json(self) -> Dict[str, Any]:
        """Render document as JSON-serializable dict."""
        return {
            "validation_type": self.validation_type.value,
            "version": self.version,
            "title": self.title,
            "system_name": self.system_name,
            "company_name": self.company_name,
            "created_at": self.created_at.isoformat(),
            "created_by": self.created_by,
            "approved_by": self.approved_by,
            "approved_at": self.approved_at.isoformat() if self.approved_at else None,
            "description": self.description,
            "scope": self.scope,
            "status": self.calculate_status().value,
            "test_cases": [
                {
                    "id": tc.id,
                    "name": tc.name,
                    "description": tc.description,
                    "preconditions": tc.preconditions,
                    "steps": tc.steps,
                    "expected_results": tc.expected_results,
                    "actual_results": tc.actual_results,
                    "status": tc.status,
                    "executed_by": tc.executed_by,
                    "executed_at": tc.executed_at.isoformat() if tc.executed_at else None,
                    "evidence_ref": tc.evidence_ref,
                }
                for tc in self.test_cases
            ],
            "traceability": [
                {
                    "requirement_id": t.requirement_id,
                    "requirement_text": t.requirement_text,
                    "test_case_ids": t.test_case_ids,
                }
                for t in self.traceability
            ],
        }

    def calculate_status(self) -> ValidationStatus:
        """Calculate overall validation status from test cases."""
        if not self.test_cases:
            return ValidationStatus.DRAFT

        statuses = [tc.status for tc in self.test_cases]

        # If any test failed, validation failed
        if any(s == "failed" for s in statuses):
            return ValidationStatus.FAILED

        # If all tests passed, validation passed
        if all(s == "passed" for s in statuses):
            return ValidationStatus.PASSED

        # If all tests pending, still draft
        if all(s == "pending" for s in statuses):
            return ValidationStatus.DRAFT

        # Mix of passed and pending = in progress
        return ValidationStatus.IN_PROGRESS


class ValidationGenerator:
    """Base class for validation document generation."""

    def __init__(
        self,
        system_name: str,
        company_name: str,
        output_dir: str = "docs/validation"
    ) -> None:
        """Initialize generator with system info."""
        self.system_name = system_name
        self.company_name = company_name
        self.output_dir = Path(output_dir)

    def generate(
        self,
        validation_type: ValidationType,
        version: str,
        created_by: str
    ) -> ValidationDocument:
        """Generate validation document."""
        title_map = {
            ValidationType.IQ: "Installation Qualification Protocol",
            ValidationType.OQ: "Operational Qualification Protocol",
            ValidationType.PQ: "Performance Qualification Protocol",
        }

        return ValidationDocument(
            validation_type=validation_type,
            version=version,
            title=title_map.get(validation_type, "Validation Protocol"),
            system_name=self.system_name,
            company_name=self.company_name,
            created_at=datetime.utcnow(),
            created_by=created_by,
            test_cases=self.generate_test_cases(),
            traceability=self.generate_requirements(),
        )

    def generate_test_cases(self) -> List[TestCase]:
        """Generate test cases. Override in subclasses."""
        return []

    def generate_requirements(self) -> List[RequirementTrace]:
        """Generate requirements traceability. Override in subclasses."""
        return []

    def save(
        self,
        document: ValidationDocument,
        format: OutputFormat = OutputFormat.MARKDOWN
    ) -> Path:
        """Save document to file."""
        self.output_dir.mkdir(parents=True, exist_ok=True)

        filename_base = f"{document.validation_type.value}_{document.version}"

        if format == OutputFormat.MARKDOWN:
            filepath = self.output_dir / f"{filename_base}.md"
            filepath.write_text(document.to_markdown())
        else:
            filepath = self.output_dir / f"{filename_base}.json"
            filepath.write_text(json.dumps(document.to_json(), indent=2))

        return filepath

    def load(self, file_path: Path) -> ValidationDocument:
        """Load document from file."""
        content = file_path.read_text()
        data = json.loads(content)

        test_cases = [
            TestCase(
                id=tc["id"],
                name=tc["name"],
                description=tc["description"],
                preconditions=tc["preconditions"],
                steps=tc["steps"],
                expected_results=tc["expected_results"],
                actual_results=tc.get("actual_results"),
                status=tc.get("status", "pending"),
                executed_by=tc.get("executed_by"),
                executed_at=datetime.fromisoformat(tc["executed_at"]) if tc.get("executed_at") else None,
                evidence_ref=tc.get("evidence_ref"),
            )
            for tc in data.get("test_cases", [])
        ]

        traceability = [
            RequirementTrace(
                requirement_id=t["requirement_id"],
                requirement_text=t["requirement_text"],
                test_case_ids=t["test_case_ids"],
            )
            for t in data.get("traceability", [])
        ]

        return ValidationDocument(
            validation_type=ValidationType(data["validation_type"]),
            version=data["version"],
            title=data["title"],
            system_name=data["system_name"],
            company_name=data["company_name"],
            created_at=datetime.fromisoformat(data["created_at"]),
            created_by=data["created_by"],
            approved_by=data.get("approved_by"),
            approved_at=datetime.fromisoformat(data["approved_at"]) if data.get("approved_at") else None,
            description=data.get("description", ""),
            scope=data.get("scope", ""),
            test_cases=test_cases,
            traceability=traceability,
        )


class IQGenerator(ValidationGenerator):
    """Installation Qualification document generator."""

    def generate_test_cases(self) -> List[TestCase]:
        """Generate IQ test cases.

        Covers:
        - Software installation verification
        - Configuration file presence
        - Database connectivity
        - Dependency verification
        - File permissions
        """
        return [
            TestCase(
                id="IQ-TC-001",
                name="Software Installation Verification",
                description="Verify that the software has been installed correctly per specifications.",
                preconditions=[
                    "Installation package available",
                    "Target system accessible",
                ],
                steps=[
                    "Check installation directory exists",
                    "Verify all required files are present",
                    "Check file integrity via checksums",
                ],
                expected_results=[
                    "Installation directory exists at expected path",
                    "All required files present",
                    "All checksums match expected values",
                ],
            ),
            TestCase(
                id="IQ-TC-002",
                name="Configuration File Verification",
                description="Verify that all configuration files are present and valid.",
                preconditions=[
                    "Software installation complete",
                ],
                steps=[
                    "Locate configuration files",
                    "Validate configuration file syntax",
                    "Verify required configuration parameters exist",
                ],
                expected_results=[
                    "Configuration files found at expected locations",
                    "All configuration files have valid syntax",
                    "All required parameters present with valid values",
                ],
            ),
            TestCase(
                id="IQ-TC-003",
                name="Database Connectivity Verification",
                description="Verify database connection can be established.",
                preconditions=[
                    "Database server running",
                    "Configuration files in place",
                ],
                steps=[
                    "Attempt database connection",
                    "Verify database schema exists",
                    "Execute test query",
                ],
                expected_results=[
                    "Database connection established successfully",
                    "Required database tables exist",
                    "Test query returns expected result",
                ],
            ),
            TestCase(
                id="IQ-TC-004",
                name="Dependency Verification",
                description="Verify all required dependencies are installed and accessible.",
                preconditions=[
                    "Software installation complete",
                ],
                steps=[
                    "Check Python version",
                    "Verify required packages installed",
                    "Check external service connectivity",
                ],
                expected_results=[
                    "Python version meets requirements (3.11+)",
                    "All required packages available",
                    "External services accessible",
                ],
            ),
            TestCase(
                id="IQ-TC-005",
                name="File Permissions Verification",
                description="Verify file permissions are correctly configured.",
                preconditions=[
                    "Software installation complete",
                ],
                steps=[
                    "Check executable file permissions",
                    "Verify log directory write access",
                    "Check configuration file read access",
                ],
                expected_results=[
                    "Executable files have correct permissions",
                    "Log directory is writable",
                    "Configuration files are readable",
                ],
            ),
        ]

    def generate_requirements(self) -> List[RequirementTrace]:
        """Generate IQ requirements traceability."""
        return [
            RequirementTrace(
                requirement_id="REQ-IQ-001",
                requirement_text="System shall be installed per documented installation procedures",
                test_case_ids=["IQ-TC-001"],
            ),
            RequirementTrace(
                requirement_id="REQ-IQ-002",
                requirement_text="System configuration shall be valid and complete",
                test_case_ids=["IQ-TC-002"],
            ),
            RequirementTrace(
                requirement_id="REQ-IQ-003",
                requirement_text="System shall connect to required database",
                test_case_ids=["IQ-TC-003"],
            ),
            RequirementTrace(
                requirement_id="REQ-IQ-004",
                requirement_text="All system dependencies shall be satisfied",
                test_case_ids=["IQ-TC-004"],
            ),
            RequirementTrace(
                requirement_id="REQ-IQ-005",
                requirement_text="File permissions shall follow security requirements",
                test_case_ids=["IQ-TC-005"],
            ),
        ]


class OQGenerator(ValidationGenerator):
    """Operational Qualification document generator."""

    def generate_test_cases(self) -> List[TestCase]:
        """Generate OQ test cases.

        Covers:
        - Sensor data ingestion
        - Data integrity verification
        - Anomaly detection functionality
        - Audit trail generation
        - Report generation
        """
        return [
            TestCase(
                id="OQ-TC-001",
                name="Sensor Data Ingestion",
                description="Verify that sensor data can be received and processed correctly.",
                preconditions=[
                    "System installed and configured",
                    "MQTT broker running",
                    "Test sensor available",
                ],
                steps=[
                    "Connect sensor to MQTT broker",
                    "Send test sensor data",
                    "Verify data received by system",
                    "Verify data stored in database",
                ],
                expected_results=[
                    "Sensor connection established",
                    "Test data transmitted successfully",
                    "System receives data within timeout",
                    "Data persisted to database correctly",
                ],
            ),
            TestCase(
                id="OQ-TC-002",
                name="Data Integrity Verification",
                description="Verify that data integrity checks function correctly.",
                preconditions=[
                    "System operational",
                    "Test data available",
                ],
                steps=[
                    "Insert sensor reading with checksum",
                    "Verify stored checksum matches computed",
                    "Attempt to modify data",
                    "Verify integrity check detects modification",
                ],
                expected_results=[
                    "Reading stored with correct checksum",
                    "Checksum verification succeeds for valid data",
                    "Modification detected by integrity check",
                    "Integrity violation logged to audit trail",
                ],
            ),
            TestCase(
                id="OQ-TC-003",
                name="Anomaly Detection Functionality",
                description="Verify that anomaly detection correctly identifies out-of-specification readings.",
                preconditions=[
                    "System operational",
                    "Control limits configured",
                ],
                steps=[
                    "Submit readings within normal range",
                    "Verify no anomaly detected",
                    "Submit reading outside control limits",
                    "Verify anomaly detected and reported",
                ],
                expected_results=[
                    "Normal readings pass without alerts",
                    "Out-of-spec readings trigger anomaly detection",
                    "Anomaly logged with correct details",
                    "Notification generated for anomaly",
                ],
            ),
            TestCase(
                id="OQ-TC-004",
                name="Audit Trail Generation",
                description="Verify that audit trail entries are created for all significant actions.",
                preconditions=[
                    "System operational",
                    "User logged in",
                ],
                steps=[
                    "Create new sensor",
                    "Verify audit entry created",
                    "Update sensor configuration",
                    "Verify update logged with before/after states",
                ],
                expected_results=[
                    "Create action logged with entity details",
                    "Update action logged with change details",
                    "Audit entries include timestamp and user",
                    "Audit trail is immutable",
                ],
            ),
            TestCase(
                id="OQ-TC-005",
                name="Report Generation",
                description="Verify that reports are generated correctly.",
                preconditions=[
                    "System operational",
                    "Test data present in database",
                ],
                steps=[
                    "Generate sensor health report",
                    "Generate compliance report",
                    "Export report in JSON format",
                    "Export report in CSV format",
                ],
                expected_results=[
                    "Sensor health report contains accurate data",
                    "Compliance report shows correct status",
                    "JSON export valid and complete",
                    "CSV export valid and complete",
                ],
            ),
        ]

    def generate_requirements(self) -> List[RequirementTrace]:
        """Generate OQ requirements traceability."""
        return [
            RequirementTrace(
                requirement_id="REQ-OQ-001",
                requirement_text="System shall receive and process sensor data via MQTT",
                test_case_ids=["OQ-TC-001"],
            ),
            RequirementTrace(
                requirement_id="REQ-OQ-002",
                requirement_text="System shall verify data integrity using cryptographic checksums",
                test_case_ids=["OQ-TC-002"],
            ),
            RequirementTrace(
                requirement_id="REQ-OQ-003",
                requirement_text="System shall detect anomalies using statistical process control",
                test_case_ids=["OQ-TC-003"],
            ),
            RequirementTrace(
                requirement_id="REQ-OQ-004",
                requirement_text="System shall maintain immutable audit trail per 21 CFR Part 11",
                test_case_ids=["OQ-TC-004"],
            ),
            RequirementTrace(
                requirement_id="REQ-OQ-005",
                requirement_text="System shall generate compliance and status reports",
                test_case_ids=["OQ-TC-005"],
            ),
        ]


class PQGenerator(ValidationGenerator):
    """Performance Qualification document generator."""

    def generate_test_cases(self) -> List[TestCase]:
        """Generate PQ test cases.

        Covers:
        - System performance under load
        - Data throughput verification
        - Long-term stability testing
        - Recovery procedures
        """
        return [
            TestCase(
                id="PQ-TC-001",
                name="System Performance Under Load",
                description="Verify system maintains performance under expected production load.",
                preconditions=[
                    "System operational",
                    "Load testing tools available",
                ],
                steps=[
                    "Simulate 100 concurrent sensor connections",
                    "Measure response time under load",
                    "Monitor system resource utilization",
                    "Verify no data loss during load test",
                ],
                expected_results=[
                    "System handles 100 concurrent connections",
                    "Response time remains under 500ms",
                    "CPU utilization below 80%",
                    "No data lost during test",
                ],
            ),
            TestCase(
                id="PQ-TC-002",
                name="Data Throughput Verification",
                description="Verify system processes expected data volume within specifications.",
                preconditions=[
                    "System operational",
                    "Test data generator available",
                ],
                steps=[
                    "Generate 10,000 sensor readings per minute",
                    "Verify all readings processed",
                    "Check database write performance",
                    "Verify query performance on large dataset",
                ],
                expected_results=[
                    "All readings received and processed",
                    "Database write latency under 10ms",
                    "Query response time under 1 second",
                    "No processing backlog accumulates",
                ],
            ),
            TestCase(
                id="PQ-TC-003",
                name="Long-term Stability Testing",
                description="Verify system remains stable during extended operation.",
                preconditions=[
                    "System operational",
                    "Monitoring tools configured",
                ],
                steps=[
                    "Run system continuously for 72 hours",
                    "Monitor memory utilization",
                    "Monitor database connection pool",
                    "Verify no service interruptions",
                ],
                expected_results=[
                    "No memory leaks detected",
                    "Connection pool remains healthy",
                    "No unexpected restarts required",
                    "All scheduled tasks complete successfully",
                ],
            ),
            TestCase(
                id="PQ-TC-004",
                name="Recovery Procedures Verification",
                description="Verify system recovers correctly from failure scenarios.",
                preconditions=[
                    "System operational",
                    "Backup available",
                ],
                steps=[
                    "Simulate database connection loss",
                    "Verify automatic reconnection",
                    "Simulate MQTT broker restart",
                    "Verify sensor data recovery",
                    "Test backup restoration procedure",
                ],
                expected_results=[
                    "Database connection restored automatically",
                    "No data loss during reconnection",
                    "MQTT connection re-established",
                    "Queued data processed after recovery",
                    "Backup restoration completes successfully",
                ],
            ),
        ]

    def generate_requirements(self) -> List[RequirementTrace]:
        """Generate PQ requirements traceability."""
        return [
            RequirementTrace(
                requirement_id="REQ-PQ-001",
                requirement_text="System shall maintain performance under production load",
                test_case_ids=["PQ-TC-001"],
            ),
            RequirementTrace(
                requirement_id="REQ-PQ-002",
                requirement_text="System shall process minimum 10,000 readings per minute",
                test_case_ids=["PQ-TC-002"],
            ),
            RequirementTrace(
                requirement_id="REQ-PQ-003",
                requirement_text="System shall remain stable during extended operation",
                test_case_ids=["PQ-TC-003"],
            ),
            RequirementTrace(
                requirement_id="REQ-PQ-004",
                requirement_text="System shall recover from failure without data loss",
                test_case_ids=["PQ-TC-004"],
            ),
        ]


def create_generator(validation_type: ValidationType) -> ValidationGenerator:
    """Factory function to create appropriate generator."""
    generators = {
        ValidationType.IQ: IQGenerator,
        ValidationType.OQ: OQGenerator,
        ValidationType.PQ: PQGenerator,
    }
    generator_class = generators.get(validation_type, ValidationGenerator)
    return generator_class(
        system_name="LibreMonitor",
        company_name="Default Company",
    )
