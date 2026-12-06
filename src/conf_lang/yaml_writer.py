"""Serialisation of evaluated configuration values to YAML."""

from typing import Any, Dict, List

INDENT_WIDTH = 2
EMPTY_MAPPING = "{}"
QUOTE = '"'
BACKSLASH = "\\"
ESCAPED_QUOTE = '\\"'


def to_yaml(value: Any) -> str:
    """Render one configuration value as a YAML document."""
    if isinstance(value, dict):
        lines = _mapping_lines(value, 0)
    else:
        lines = [_scalar(value)]
    return "\n".join(lines) + "\n"


def _mapping_lines(mapping: Dict[str, Any], depth: int) -> List[str]:
    """Render mapping entries as indented YAML lines."""
    if not mapping:
        return [EMPTY_MAPPING]
    padding = " " * (depth * INDENT_WIDTH)
    lines: List[str] = []
    for key, item in mapping.items():
        if isinstance(item, dict) and item:
            lines.append(f"{padding}{key}:")
            lines.extend(_mapping_lines(item, depth + 1))
        else:
            lines.append(f"{padding}{key}: {_inline(item)}")
    return lines


def _inline(value: Any) -> str:
    """Render a value that fits into a single YAML line."""
    if isinstance(value, dict):
        return EMPTY_MAPPING
    return _scalar(value)


def _scalar(value: Any) -> str:
    """Render a number or a string as a YAML scalar."""
    if isinstance(value, int):
        return str(value)
    return _quote(str(value))


def _quote(text: str) -> str:
    """Return a double quoted YAML string with escaped specials."""
    escaped = text.replace(BACKSLASH, BACKSLASH * 2)
    escaped = escaped.replace(QUOTE, ESCAPED_QUOTE)
    return QUOTE + escaped + QUOTE
