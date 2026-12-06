"""Tests for the parser of the configuration language."""

import pytest

from conf_lang.errors import ParseError
from conf_lang.parser import build_parser, parse_source

DICTIONARY_SOURCE = "{ host : 'local'; port : 80; }"
COMMENTED_SOURCE = "/* заметка */ 42"
MULTILINE_SOURCE = "/*\n  заметка\n*/\n42"
VARIABLE_SOURCE = "var A := 1; ?(A)"
BAD_CHARACTER_SOURCE = "{ name : $ }"
MISSING_SEMICOLON_SOURCE = "{ name : 1 }"
CYRILLIC_NAME_SOURCE = "{ имя : 1; }"
MULTILINE_ERROR_SOURCE = "{\n  name : 1\n}"
UNCLOSED_COMMENT_SOURCE = "/* заметка"


@pytest.fixture(scope="module")
def parser():
    """Return a parser that is shared by all tests."""
    return build_parser()


@pytest.mark.parametrize(
    "source",
    [
        "42",
        DICTIONARY_SOURCE,
        COMMENTED_SOURCE,
        MULTILINE_SOURCE,
        "{}",
        VARIABLE_SOURCE,
    ],
)
def test_accepts_valid_source(parser, source):
    """Valid sources are parsed without exceptions."""
    assert parse_source(source, parser) is not None


def test_reports_unexpected_character(parser):
    """An unknown character is reported with a message."""
    with pytest.raises(ParseError) as info:
        parse_source(BAD_CHARACTER_SOURCE, parser)
    assert "неожиданный символ" in str(info.value)


def test_reports_unclosed_comment(parser):
    """An unclosed comment is reported as a comment problem."""
    with pytest.raises(ParseError) as info:
        parse_source(UNCLOSED_COMMENT_SOURCE, parser)
    assert "не закрыт" in str(info.value)


def test_reports_missing_semicolon(parser):
    """A missing semicolon is reported as an unexpected element."""
    with pytest.raises(ParseError) as info:
        parse_source(MISSING_SEMICOLON_SOURCE, parser)
    assert "неожиданный элемент" in str(info.value)


def test_reports_end_of_file(parser):
    """An empty source has no configuration value."""
    with pytest.raises(ParseError) as info:
        parse_source("", parser)
    assert "конец файла" in str(info.value)


def test_reports_ascii_name_restriction(parser):
    """Names are limited to latin letters and the underscore."""
    with pytest.raises(ParseError) as info:
        parse_source(CYRILLIC_NAME_SOURCE, parser)
    assert "неожиданный символ" in str(info.value)


def test_reports_line_and_column(parser):
    """The reported position points to the broken line."""
    with pytest.raises(ParseError) as info:
        parse_source(MULTILINE_ERROR_SOURCE, parser)
    assert info.value.line == 3
    assert "строка 3" in str(info.value)
