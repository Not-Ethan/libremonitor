# Task 6: Validation Protocol Generator

## System Overview

Task 6 implements the computerized system validation (CSV) documentation generator for LibreMonitor, producing GAMP 5 compliant IQ/OQ/PQ documents from system configuration. The generator creates Installation Qualification, Operational Qualification, and Performance Qualification protocols with associated test scripts, expected results, and evidence templates. All validation activities are logged to the audit trail, and generated documents include version control, approval workflows, and traceability matrices linking requirements to test cases.

## Files to Implement

### src/libremonitor/validation/__init__.py

**Responsibilities:**
- Export validation generator classes
- Provide convenient imports for validation functionality

**Public Interface:**
```python
from libremonitor.validation.generator import (
    ValidationGenerator,
    IQGenerator,
    OQGenerator,
    PQGenerator,
    ValidationDocument,
    TestCase,
)

__all__ = [
    "ValidationGenerator",
    "IQGenerator",
    "OQGenerator",
    "PQGenerator",
    "ValidationDocument",
    "TestCase",
]
```

**Dependencies:**
- libremonitor.validation.generator

### src/libremonitor/validation/generator.py

**Responsibilities:**
- Generate IQ documents (system installation verification)
- Generate OQ documents (operational testing)
- Generate PQ documents (performance validation)
- Create test case templates with expected results
- Output documents in Markdown and JSON formats
- Log all validation activities to audit trail

**Public Interface:**
```python
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
from pathlib import Path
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
        ...

    def to_json(self) -> Dict[str, Any]:
        """Render document as JSON-serializable dict."""
        ...

    def calculate_status(self) -> ValidationStatus:
        """Calculate overall validation status from test cases."""
        ...

class ValidationGenerator:
    """Base class for validation document generation."""

    def __init__(
        self,
        system_name: str,
        company_name: str,
        output_dir: str = "docs/validation"
    ) -> None:
        """Initialize generator with system info."""
        ...

    def generate(
        self,
        validation_type: ValidationType,
        version: str,
        created_by: str
    ) -> ValidationDocument:
        """Generate validation document."""
        ...

    def save(
        self,
        document: ValidationDocument,
        format: OutputFormat = OutputFormat.MARKDOWN
    ) -> Path:
        """Save document to file."""
        ...

    def load(self, file_path: Path) -> ValidationDocument:
        """Load document from file."""
        ...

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
        ...

    def generate_requirements(self) -> List[RequirementTrace]:
        """Generate IQ requirements traceability."""
        ...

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
        ...

    def generate_requirements(self) -> List[RequirementTrace]:
        """Generate OQ requirements traceability."""
        ...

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
        ...

    def generate_requirements(self) -> List[RequirementTrace]:
        """Generate PQ requirements traceability."""
        ...

def create_generator(validation_type: ValidationType) -> ValidationGenerator:
    """Factory function to create appropriate generator."""
    ...
```

**Dependencies:**
- pathlib (standard library)
- json (standard library)
- libremonitor.models.validation (ValidationType, ValidationStatus)
- libremonitor.security.audit (AuditLogger, audit_context)
- libremonitor.config (ValidationSettings)

**Example Usage:**
```python
from libremonitor.validation import IQGenerator, OQGenerator, OutputFormat
from libremonitor.models.validation import ValidationType

# Generate IQ document
iq_gen = IQGenerator(
    system_name="LibreMonitor",
    company_name="MedTech Corp"
)
iq_doc = iq_gen.generate(
    validation_type=ValidationType.IQ,
    version="1.0",
    created_by="quality_engineer"
)

# Save as Markdown
iq_gen.save(iq_doc, OutputFormat.MARKDOWN)

# Generate OQ document
oq_gen = OQGenerator(
    system_name="LibreMonitor",
    company_name="MedTech Corp"
)
oq_doc = oq_gen.generate(
    validation_type=ValidationType.OQ,
    version="1.0",
    created_by="quality_engineer"
)

# Check status
print(f"IQ Status: {iq_doc.calculate_status()}")
```

### src/libremonitor/validation/templates/

**Responsibilities:**
- Store template fragments for document generation
- Provide consistent formatting across documents

This directory will contain template files used by the generators.

**Files:**

#### src/libremonitor/validation/templates/__init__.py

```python
"""Validation document templates."""

from pathlib import Path

TEMPLATES_DIR = Path(__file__).parent

def get_template(name: str) -> str:
    """Load template content by name."""
    template_path = TEMPLATES_DIR / f"{name}.md"
    if template_path.exists():
        return template_path.read_text()
    return ""
```

#### src/libremonitor/validation/templates/iq_header.md

```markdown
# Installation Qualification Protocol

## Document Information
| Field | Value |
|-------|-------|
| System Name | {{ system_name }} |
| Version | {{ version }} |
| Company | {{ company_name }} |
| Document ID | IQ-{{ version }} |
| Created | {{ created_at }} |
| Created By | {{ created_by }} |
| Status | {{ status }} |

## Purpose
This Installation Qualification (IQ) protocol verifies that the {{ system_name }} system has been properly installed per specifications and that all components are present and correctly configured.

## Scope
{{ scope }}
```

#### src/libremonitor/validation/templates/oq_header.md

```markdown
# Operational Qualification Protocol

## Document Information
| Field | Value |
|-------|-------|
| System Name | {{ system_name }} |
| Version | {{ version }} |
| Company | {{ company_name }} |
| Document ID | OQ-{{ version }} |
| Created | {{ created_at }} |
| Created By | {{ created_by }} |
| Status | {{ status }} |

## Purpose
This Operational Qualification (OQ) protocol verifies that the {{ system_name }} system operates correctly throughout all anticipated operating ranges and performs all intended functions.

## Scope
{{ scope }}
```

#### src/libremonitor/validation/templates/pq_header.md

```markdown
# Performance Qualification Protocol

## Document Information
| Field | Value |
|-------|-------|
| System Name | {{ system_name }} |
| Version | {{ version }} |
| Company | {{ company_name }} |
| Document ID | PQ-{{ version }} |
| Created | {{ created_at }} |
| Created By | {{ created_by }} |
| Status | {{ status }} |

## Purpose
This Performance Qualification (PQ) protocol verifies that the {{ system_name }} system consistently performs as intended under real-world conditions and meets all performance specifications.

## Scope
{{ scope }}
```

#### src/libremonitor/validation/templates/test_case.md

```markdown
## Test Case {{ id }}: {{ name }}

**Description:** {{ description }}

### Preconditions
{% for precondition in preconditions %}
- {{ precondition }}
{% endfor %}

### Test Steps
{% for step in steps %}
{{ loop.index }}. {{ step }}
{% endfor %}

### Expected Results
{% for result in expected_results %}
- {{ result }}
{% endfor %}

### Actual Results
{% for result in actual_results %}
- {{ result }}
{% endfor %}

| Status | Executed By | Executed Date | Evidence |
|--------|-------------|---------------|----------|
| {{ status }} | {{ executed_by }} | {{ executed_at }} | {{ evidence_ref }} |
```

## Dependency Contracts (Read-Only)

These interfaces are imported but NOT implemented by this task:

### From task-1: src/libremonitor/config.py

```python
class ValidationSettings(BaseSettings):
    output_dir: str
    company_name: str
    system_name: str

def get_settings() -> Settings: ...
```

### From task-2: src/libremonitor/models/validation.py

```python
class ValidationType(PyEnum):
    IQ = "iq"
    OQ = "oq"
    PQ = "pq"

class ValidationStatus(PyEnum):
    DRAFT = "draft"
    IN_PROGRESS = "in_progress"
    PASSED = "passed"
    FAILED = "failed"

class ValidationRecord(Base):
    validation_type: Mapped[ValidationType]
    version: Mapped[str]
    status: Mapped[ValidationStatus]
    created_by: Mapped[str]
    document_path: Mapped[str]
```

### From task-5: src/libremonitor/security/audit.py

```python
class AuditLogger:
    def log(self, action: AuditAction, entity_type: str, entity_id: str, ...) -> AuditEntry: ...

@contextmanager
def audit_context(user_id: str, ip_address: Optional[str] = None): ...
```

### From task-2: src/libremonitor/database/queries.py

```python
class ValidationQueries:
    @staticmethod
    def create_validation_record(session: Session, record: ValidationRecord) -> ValidationRecord: ...
```

## Test Expectations

### Unit Tests

Tests should verify:
- [ ] `test_test_case_creation`: TestCase creates with required fields (id, name, steps, expected_results)
- [ ] `test_test_case_default_status`: TestCase defaults to status="pending"
- [ ] `test_requirement_trace_creation`: RequirementTrace creates with requirement_id and test_case_ids
- [ ] `test_validation_document_creation`: ValidationDocument creates with validation_type, version, title
- [ ] `test_validation_document_to_markdown`: to_markdown() returns valid Markdown string with all sections
- [ ] `test_validation_document_to_json`: to_json() returns serializable dict with all fields
- [ ] `test_calculate_status_all_pending`: calculate_status() returns DRAFT when all tests pending
- [ ] `test_calculate_status_all_passed`: calculate_status() returns PASSED when all tests passed
- [ ] `test_calculate_status_any_failed`: calculate_status() returns FAILED when any test failed
- [ ] `test_calculate_status_in_progress`: calculate_status() returns IN_PROGRESS when some passed/pending
- [ ] `test_validation_generator_init`: ValidationGenerator initializes with system_name, company_name
- [ ] `test_iq_generator_test_cases`: IQGenerator.generate_test_cases() returns list of TestCase
- [ ] `test_iq_generator_covers_installation`: IQ test cases include installation verification
- [ ] `test_iq_generator_covers_config`: IQ test cases include configuration verification
- [ ] `test_oq_generator_test_cases`: OQGenerator.generate_test_cases() returns list of TestCase
- [ ] `test_oq_generator_covers_data_ingestion`: OQ test cases include sensor data ingestion
- [ ] `test_oq_generator_covers_anomaly`: OQ test cases include anomaly detection
- [ ] `test_pq_generator_test_cases`: PQGenerator.generate_test_cases() returns list of TestCase
- [ ] `test_pq_generator_covers_performance`: PQ test cases include performance under load
- [ ] `test_generator_save_markdown`: save() creates .md file with correct content
- [ ] `test_generator_save_json`: save() creates .json file with correct content
- [ ] `test_generator_load`: load() reconstructs ValidationDocument from file
- [ ] `test_create_generator_factory`: create_generator() returns correct generator type
- [ ] `test_get_template`: get_template() loads template content

### Test Data Requirements
- Sample system configuration (system_name="TestSystem", company_name="TestCorp")
- Sample test cases for each validation type
- Expected Markdown output fragments for verification
- Expected JSON structure for verification
- Temporary directory for file save/load tests

### Mocking Requirements
- AuditLogger should be mocked (avoid database writes)
- File system operations should use temporary directories
- ValidationQueries should be mocked
- audit_context should be mocked or use test context
