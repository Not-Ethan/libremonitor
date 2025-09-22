"""Validation document templates."""

from pathlib import Path

TEMPLATES_DIR = Path(__file__).parent


def get_template(name: str) -> str:
    """Load template content by name."""
    template_path = TEMPLATES_DIR / f"{name}.md"
    if template_path.exists():
        return template_path.read_text()
    return ""
