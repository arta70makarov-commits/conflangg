"""Tests that the bundled examples match their YAML files."""

from pathlib import Path

import pytest

from conf_lang.cli import translate

EXAMPLES_DIR = Path(__file__).resolve().parents[1] / "examples"
EXAMPLE_NAMES = ["webserver", "pipeline", "monitoring"]


@pytest.mark.parametrize("name", EXAMPLE_NAMES)
def test_example_produces_expected_yaml(name):
    """Each example is translated into the documented YAML."""
    source_path = EXAMPLES_DIR / (name + ".cfg")
    expected_path = EXAMPLES_DIR / (name + ".yaml")
    source = source_path.read_text(encoding="utf-8")
    expected = expected_path.read_text(encoding="utf-8")
    assert translate(source) == expected
