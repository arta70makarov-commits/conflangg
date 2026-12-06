"""Tests for the constant evaluation stage."""

import pytest

from conf_lang.errors import EvaluationError
from conf_lang.evaluator import Evaluator
from conf_lang.parser import parse_source


def evaluate(text: str) -> object:
    """Parse and evaluate a source text."""
    return Evaluator().evaluate(parse_source(text))


def test_returns_number():
    """A single number becomes an integer."""
    assert evaluate("+7") == 7
    assert evaluate("-12") == -12


def test_returns_string():
    """Quotes are removed from a string literal."""
    assert evaluate("'строка'") == "строка"


def test_builds_dictionary():
    """Dictionary pairs become a mapping."""
    assert evaluate("{ a : 1; b : 'x'; }") == {"a": 1, "b": "x"}


def test_substitutes_constant():
    """A reference is replaced with the declared value."""
    source = "var PORT := 8080; { port : ?(PORT); }"
    assert evaluate(source) == {"port": 8080}


def test_substitutes_nested_constants():
    """Constants may reference earlier constants."""
    source = "var A := 2; var B := ?(A); { b : ?(B); }"
    assert evaluate(source) == {"b": 2}


def test_substitutes_dictionary_constant():
    """A constant may hold a whole dictionary."""
    source = "var BASE := { host : 'local'; }; { db : ?(BASE); }"
    assert evaluate(source) == {"db": {"host": "local"}}


def test_keeps_deep_nesting():
    """Nested dictionaries keep their structure."""
    source = "{ a : { b : { c : 1; }; }; }"
    assert evaluate(source) == {"a": {"b": {"c": 1}}}


def test_builds_empty_dictionary():
    """An empty dictionary is allowed."""
    assert evaluate("{}") == {}


def test_rejects_repeated_declaration():
    """A constant cannot be declared twice."""
    source = "var A := 1; var A := 2; { a : ?(A); }"
    with pytest.raises(EvaluationError) as info:
        evaluate(source)
    assert "повторное объявление" in str(info.value)


def test_rejects_unknown_constant():
    """A reference to an unknown constant is an error."""
    with pytest.raises(EvaluationError) as info:
        evaluate("{ a : ?(MISSING); }")
    assert "неизвестная константа" in str(info.value)


def test_rejects_repeated_key():
    """A dictionary cannot repeat a key."""
    with pytest.raises(EvaluationError) as info:
        evaluate("{ a : 1; a : 2; }")
    assert "повторяющийся ключ" in str(info.value)


def test_reports_error_position():
    """Semantic errors carry a source position."""
    source = "{\n  a : 1;\n  a : 2;\n}"
    with pytest.raises(EvaluationError) as info:
        evaluate(source)
    assert info.value.line == 3
