"""Tests for the YAML rendering stage."""

from conf_lang.yaml_writer import to_yaml


def test_renders_number():
    """Numbers are rendered without quotes."""
    assert to_yaml(42) == "42\n"


def test_renders_string():
    """Strings are rendered in double quotes."""
    assert to_yaml("text") == '"text"\n'


def test_renders_cyrillic_string():
    """Cyrillic text is kept unchanged."""
    assert to_yaml("строка") == '"строка"\n'


def test_escapes_quotes():
    """A quote inside a string is escaped."""
    assert to_yaml('a"b') == '"a\\"b"\n'


def test_escapes_backslash():
    """A backslash inside a string is escaped."""
    assert to_yaml("a\\b") == '"a\\\\b"\n'


def test_renders_mapping():
    """Scalar entries are rendered one per line."""
    value = {"host": "local", "port": 80}
    assert to_yaml(value) == 'host: "local"\nport: 80\n'


def test_renders_nested_mapping():
    """Nested mappings are indented by two spaces."""
    value = {"db": {"host": "local"}}
    assert to_yaml(value) == 'db:\n  host: "local"\n'


def test_renders_empty_mapping():
    """An empty mapping is rendered inline."""
    assert to_yaml({}) == "{}\n"
    assert to_yaml({"cache": {}}) == "cache: {}\n"
