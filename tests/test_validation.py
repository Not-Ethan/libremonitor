"""Tests for validation protocol generator module."""

import json
import tempfile
from datetime import datetime
from pathlib import Path

import pytest

from libremonitor.models.validation import ValidationType, ValidationStatus
from libremonitor.validation.generator import (
    OutputFormat,
    TestCase,
    RequirementTrace,
    ValidationDocument,
    ValidationGenerator,
    IQGenerator,
    OQGenerator,
    PQGenerator,
    create_generator,
)


class TestTestCase:
    """Tests for TestCase dataclass."""

    def test_basic_test_case(self):
        """Test basic test case creation."""
        tc = TestCase(
            id="TC-001",
            name="Test Case 1",
            description="Description",
            preconditions=["Precond 1"],
            steps=["Step 1", "Step 2"],
            expected_results=["Result 1", "Result 2"],
        )
        assert tc.id == "TC-001"
        assert tc.status == "pending"
        assert tc.executed_by is None
        assert tc.executed_at is None

    def test_executed_test_case(self):
        """Test executed test case."""
        now = datetime.utcnow()
        tc = TestCase(
            id="TC-001",
            name="Test Case 1",
            description="Description",
            preconditions=["Precond 1"],
            steps=["Step 1"],
            expected_results=["Result 1"],
            actual_results=["Actual 1"],
            status="passed",
            executed_by="tester@example.com",
            executed_at=now,
            evidence_ref="EVD-001",
        )
        assert tc.status == "passed"
        assert tc.executed_by == "tester@example.com"
        assert tc.executed_at == now
        assert tc.evidence_ref == "EVD-001"


class TestRequirementTrace:
    """Tests for RequirementTrace dataclass."""

    def test_requirement_trace(self):
        """Test requirement traceability link."""
        trace = RequirementTrace(
            requirement_id="REQ-001",
            requirement_text="System shall do X",
            test_case_ids=["TC-001", "TC-002"],
        )
        assert trace.requirement_id == "REQ-001"
        assert len(trace.test_case_ids) == 2


class TestValidationDocument:
    """Tests for ValidationDocument class."""

    @pytest.fixture
    def sample_document(self):
        """Create sample validation document."""
        return ValidationDocument(
            validation_type=ValidationType.IQ,
            version="1.0",
            title="Installation Qualification Protocol",
            system_name="TestSystem",
            company_name="TestCompany",
            created_at=datetime(2024, 1, 15, 10, 0, 0),
            created_by="author@example.com",
            description="Test IQ protocol",
            scope="All components",
            test_cases=[
                TestCase(
                    id="IQ-TC-001",
                    name="Installation Test",
                    description="Verify installation",
                    preconditions=["Package available"],
                    steps=["Install software", "Verify files"],
                    expected_results=["Installation complete", "Files present"],
                ),
                TestCase(
                    id="IQ-TC-002",
                    name="Config Test",
                    description="Verify configuration",
                    preconditions=["Installation complete"],
                    steps=["Check config files"],
                    expected_results=["Config valid"],
                ),
            ],
            traceability=[
                RequirementTrace(
                    requirement_id="REQ-001",
                    requirement_text="System installed correctly",
                    test_case_ids=["IQ-TC-001"],
                ),
            ],
        )

    def test_calculate_status_draft(self, sample_document):
        """Test status calculation for draft document."""
        # All tests pending = DRAFT
        status = sample_document.calculate_status()
        assert status == ValidationStatus.DRAFT

    def test_calculate_status_in_progress(self, sample_document):
        """Test status calculation for in-progress document."""
        sample_document.test_cases[0].status = "passed"
        status = sample_document.calculate_status()
        assert status == ValidationStatus.IN_PROGRESS

    def test_calculate_status_passed(self, sample_document):
        """Test status calculation when all tests pass."""
        for tc in sample_document.test_cases:
            tc.status = "passed"
        status = sample_document.calculate_status()
        assert status == ValidationStatus.PASSED

    def test_calculate_status_failed(self, sample_document):
        """Test status calculation when any test fails."""
        sample_document.test_cases[0].status = "passed"
        sample_document.test_cases[1].status = "failed"
        status = sample_document.calculate_status()
        assert status == ValidationStatus.FAILED

    def test_calculate_status_empty(self):
        """Test status calculation with no test cases."""
        doc = ValidationDocument(
            validation_type=ValidationType.IQ,
            version="1.0",
            title="Empty IQ",
            system_name="Test",
            company_name="Test",
            created_at=datetime.utcnow(),
            created_by="author",
        )
        assert doc.calculate_status() == ValidationStatus.DRAFT

    def test_to_json(self, sample_document):
        """Test JSON serialization."""
        data = sample_document.to_json()

        assert data["validation_type"] == "iq"
        assert data["version"] == "1.0"
        assert data["system_name"] == "TestSystem"
        assert data["company_name"] == "TestCompany"
        assert len(data["test_cases"]) == 2
        assert len(data["traceability"]) == 1

        # Verify test case structure
        tc = data["test_cases"][0]
        assert tc["id"] == "IQ-TC-001"
        assert tc["status"] == "pending"
        assert "Install software" in tc["steps"]

    def test_to_markdown(self, sample_document):
        """Test Markdown rendering."""
        md = sample_document.to_markdown()

        # Should contain key sections
        assert "## Test Cases" in md
        assert "## Traceability Matrix" in md
        assert "## Approval" in md
        assert "IQ-TC-001" in md
        assert "IQ-TC-002" in md


class TestValidationGenerator:
    """Tests for ValidationGenerator base class."""

    @pytest.fixture
    def generator(self):
        """Create validation generator."""
        return ValidationGenerator(
            system_name="TestSystem",
            company_name="TestCompany",
            output_dir="test/validation",
        )

    def test_init(self, generator):
        """Test generator initialization."""
        assert generator.system_name == "TestSystem"
        assert generator.company_name == "TestCompany"
        assert generator.output_dir == Path("test/validation")

    def test_generate_base(self, generator):
        """Test base generate method."""
        doc = generator.generate(
            validation_type=ValidationType.IQ,
            version="1.0",
            created_by="author@example.com",
        )

        assert doc.validation_type == ValidationType.IQ
        assert doc.version == "1.0"
        assert doc.system_name == "TestSystem"
        assert doc.company_name == "TestCompany"
        assert doc.created_by == "author@example.com"
        assert doc.title == "Installation Qualification Protocol"

    def test_generate_oq_title(self, generator):
        """Test OQ document title."""
        doc = generator.generate(
            validation_type=ValidationType.OQ,
            version="1.0",
            created_by="author",
        )
        assert doc.title == "Operational Qualification Protocol"

    def test_generate_pq_title(self, generator):
        """Test PQ document title."""
        doc = generator.generate(
            validation_type=ValidationType.PQ,
            version="1.0",
            created_by="author",
        )
        assert doc.title == "Performance Qualification Protocol"

    def test_save_markdown(self, generator):
        """Test saving document as Markdown."""
        doc = generator.generate(
            validation_type=ValidationType.IQ,
            version="1.0",
            created_by="author",
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            generator.output_dir = Path(tmpdir)
            filepath = generator.save(doc, format=OutputFormat.MARKDOWN)

            assert filepath.exists()
            assert filepath.suffix == ".md"
            content = filepath.read_text()
            assert "TestSystem" in content

    def test_save_json(self, generator):
        """Test saving document as JSON."""
        doc = generator.generate(
            validation_type=ValidationType.IQ,
            version="1.0",
            created_by="author",
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            generator.output_dir = Path(tmpdir)
            filepath = generator.save(doc, format=OutputFormat.JSON)

            assert filepath.exists()
            assert filepath.suffix == ".json"
            data = json.loads(filepath.read_text())
            assert data["system_name"] == "TestSystem"

    def test_load_document(self, generator):
        """Test loading document from JSON file."""
        doc = generator.generate(
            validation_type=ValidationType.IQ,
            version="1.0",
            created_by="author",
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            generator.output_dir = Path(tmpdir)
            filepath = generator.save(doc, format=OutputFormat.JSON)

            loaded = generator.load(filepath)

            assert loaded.validation_type == ValidationType.IQ
            assert loaded.version == "1.0"
            assert loaded.system_name == "TestSystem"


class TestIQGenerator:
    """Tests for Installation Qualification generator."""

    @pytest.fixture
    def generator(self):
        """Create IQ generator."""
        return IQGenerator(
            system_name="TestSystem",
            company_name="TestCompany",
        )

    def test_generate_test_cases(self, generator):
        """Test IQ test case generation."""
        test_cases = generator.generate_test_cases()

        # Should have standard IQ test cases
        assert len(test_cases) >= 5

        # Check for expected test case IDs
        ids = {tc.id for tc in test_cases}
        expected = {"IQ-TC-001", "IQ-TC-002", "IQ-TC-003", "IQ-TC-004", "IQ-TC-005"}
        assert expected.issubset(ids)

        # Verify test case structure
        for tc in test_cases:
            assert tc.id.startswith("IQ-TC-")
            assert len(tc.preconditions) > 0
            assert len(tc.steps) > 0
            assert len(tc.expected_results) > 0

    def test_generate_requirements(self, generator):
        """Test IQ requirements generation."""
        requirements = generator.generate_requirements()

        assert len(requirements) >= 5

        # Check requirement IDs
        ids = {r.requirement_id for r in requirements}
        expected = {"REQ-IQ-001", "REQ-IQ-002", "REQ-IQ-003", "REQ-IQ-004", "REQ-IQ-005"}
        assert expected.issubset(ids)

        # Verify each requirement has test case links
        for req in requirements:
            assert len(req.test_case_ids) > 0


class TestOQGenerator:
    """Tests for Operational Qualification generator."""

    @pytest.fixture
    def generator(self):
        """Create OQ generator."""
        return OQGenerator(
            system_name="TestSystem",
            company_name="TestCompany",
        )

    def test_generate_test_cases(self, generator):
        """Test OQ test case generation."""
        test_cases = generator.generate_test_cases()

        assert len(test_cases) >= 5

        ids = {tc.id for tc in test_cases}
        expected = {"OQ-TC-001", "OQ-TC-002", "OQ-TC-003", "OQ-TC-004", "OQ-TC-005"}
        assert expected.issubset(ids)

        # OQ tests should cover operational aspects
        names = [tc.name.lower() for tc in test_cases]
        assert any("sensor" in name or "data" in name for name in names)
        assert any("audit" in name for name in names)

    def test_generate_requirements(self, generator):
        """Test OQ requirements generation."""
        requirements = generator.generate_requirements()

        assert len(requirements) >= 5

        ids = {r.requirement_id for r in requirements}
        expected = {"REQ-OQ-001", "REQ-OQ-002", "REQ-OQ-003", "REQ-OQ-004", "REQ-OQ-005"}
        assert expected.issubset(ids)


class TestPQGenerator:
    """Tests for Performance Qualification generator."""

    @pytest.fixture
    def generator(self):
        """Create PQ generator."""
        return PQGenerator(
            system_name="TestSystem",
            company_name="TestCompany",
        )

    def test_generate_test_cases(self, generator):
        """Test PQ test case generation."""
        test_cases = generator.generate_test_cases()

        assert len(test_cases) >= 4

        ids = {tc.id for tc in test_cases}
        expected = {"PQ-TC-001", "PQ-TC-002", "PQ-TC-003", "PQ-TC-004"}
        assert expected.issubset(ids)

        # PQ tests should cover performance aspects
        names = [tc.name.lower() for tc in test_cases]
        assert any("performance" in name or "load" in name for name in names)
        assert any("stability" in name for name in names)

    def test_generate_requirements(self, generator):
        """Test PQ requirements generation."""
        requirements = generator.generate_requirements()

        assert len(requirements) >= 4

        ids = {r.requirement_id for r in requirements}
        expected = {"REQ-PQ-001", "REQ-PQ-002", "REQ-PQ-003", "REQ-PQ-004"}
        assert expected.issubset(ids)


class TestCreateGenerator:
    """Tests for generator factory function."""

    def test_create_iq_generator(self):
        """Test creating IQ generator."""
        generator = create_generator(ValidationType.IQ)
        assert isinstance(generator, IQGenerator)

    def test_create_oq_generator(self):
        """Test creating OQ generator."""
        generator = create_generator(ValidationType.OQ)
        assert isinstance(generator, OQGenerator)

    def test_create_pq_generator(self):
        """Test creating PQ generator."""
        generator = create_generator(ValidationType.PQ)
        assert isinstance(generator, PQGenerator)

    def test_generator_default_values(self):
        """Test generator uses default values."""
        generator = create_generator(ValidationType.IQ)
        assert generator.system_name == "LibreMonitor"
        assert generator.company_name == "Default Company"
