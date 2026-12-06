"""Translation of a syntax tree into plain configuration values."""

from typing import Any, Dict, Tuple

from lark import Tree

from .errors import NO_POSITION, EvaluationError

DECLARATION_RULE = "declaration"
DICTIONARY_RULE = "dictionary"
REFERENCE_RULE = "reference"
NUMBER_RULE = "number"
STRING_RULE = "string"
UNDEFINED_TEMPLATE = "неизвестная константа «{name}»"
REDEFINED_TEMPLATE = "повторное объявление константы «{name}»"
DUPLICATE_KEY_TEMPLATE = "повторяющийся ключ «{name}»"
UNKNOWN_RULE_TEMPLATE = "неизвестная конструкция «{rule}»"


class Evaluator:
    """Resolve constants declared with ``var`` and build Python values."""

    def __init__(self) -> None:
        """Create an evaluator with an empty constant table."""
        self._constants: Dict[str, Any] = {}

    def evaluate(self, tree: Tree) -> Any:
        """Evaluate a program and return its configuration value."""
        children = list(tree.children)
        value_node = children.pop()
        for node in children:
            self._declare(node)
        return self._build(value_node)

    def _declare(self, node: Tree) -> None:
        """Remember the value of one constant declaration."""
        name = node.children[0].value
        if name in self._constants:
            raise EvaluationError(
                REDEFINED_TEMPLATE.format(name=name), *_position(node)
            )
        self._constants[name] = self._build(node.children[1])

    def _build(self, node: Tree) -> Any:
        """Convert a single value node into a Python object."""
        rule = node.data
        if rule == NUMBER_RULE:
            return int(node.children[0].value)
        if rule == STRING_RULE:
            return node.children[0].value[1:-1]
        if rule == DICTIONARY_RULE:
            return self._dictionary(node)
        if rule == REFERENCE_RULE:
            return self._reference(node)
        raise EvaluationError(UNKNOWN_RULE_TEMPLATE.format(rule=rule))

    def _dictionary(self, node: Tree) -> Dict[str, Any]:
        """Build a dictionary from its key and value pairs."""
        result: Dict[str, Any] = {}
        for pair in node.children:
            name = pair.children[0].value
            if name in result:
                raise EvaluationError(
                    DUPLICATE_KEY_TEMPLATE.format(name=name),
                    *_position(pair),
                )
            result[name] = self._build(pair.children[1])
        return result

    def _reference(self, node: Tree) -> Any:
        """Return the value of a constant used as ``?(name)``."""
        name = node.children[0].value
        if name not in self._constants:
            raise EvaluationError(
                UNDEFINED_TEMPLATE.format(name=name), *_position(node)
            )
        return self._constants[name]


def _position(node: Tree) -> Tuple[int, int]:
    """Return the line and column recorded for a syntax tree node."""
    meta = getattr(node, "meta", None)
    line = _as_position(getattr(meta, "line", None))
    column = _as_position(getattr(meta, "column", None))
    return line, column


def _as_position(value: object) -> int:
    """Return a usable source position or the neutral value."""
    if isinstance(value, int) and value > NO_POSITION:
        return value
    return NO_POSITION
