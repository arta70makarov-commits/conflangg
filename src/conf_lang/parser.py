"""Parsing of the educational configuration language."""

from importlib import resources
from typing import Optional

from lark import Lark, Tree
from lark.exceptions import (
    UnexpectedCharacters,
    UnexpectedEOF,
    UnexpectedInput,
    UnexpectedToken,
)

from .errors import NO_POSITION, ParseError

GRAMMAR_FILE = "grammar.lark"
COMMENT_OPENING = "/*"
CHARACTER_TEMPLATE = "неожиданный символ «{char}»"
TOKEN_TEMPLATE = "неожиданный элемент «{token}»"
EOF_MESSAGE = "неожиданный конец файла"
EOF_TOKEN = "$END"
UNCLOSED_COMMENT_MESSAGE = "многострочный комментарий не закрыт"
BROKEN_INPUT_MESSAGE = "не удалось разобрать текст конфигурации"


def grammar_source() -> str:
    """Return the grammar text shipped inside the package."""
    path = resources.files(__package__).joinpath(GRAMMAR_FILE)
    return path.read_text(encoding="utf-8")


def build_parser() -> Lark:
    """Build a LALR parser for the configuration grammar."""
    return Lark(grammar_source(), parser="lalr", propagate_positions=True)


def parse_source(text: str, parser: Optional[Lark] = None) -> Tree:
    """Parse source text and return its syntax tree."""
    engine = parser if parser is not None else build_parser()
    try:
        return engine.parse(text)
    except UnexpectedCharacters as error:
        raise _character_error(error, text) from error
    except UnexpectedEOF as error:
        raise _position_error(EOF_MESSAGE, error) from error
    except UnexpectedToken as error:
        raise _token_error(error) from error
    except UnexpectedInput as error:
        raise _position_error(BROKEN_INPUT_MESSAGE, error) from error


def _character_error(error: UnexpectedCharacters, text: str) -> ParseError:
    """Describe an unexpected character or an unclosed comment."""
    position = _position_value(error, "pos_in_stream")
    if text[position:].startswith(COMMENT_OPENING):
        message = UNCLOSED_COMMENT_MESSAGE
    else:
        message = CHARACTER_TEMPLATE.format(char=error.char)
    return _position_error(message, error)


def _token_error(error: UnexpectedToken) -> ParseError:
    """Describe an unexpected token or an unexpected end of file."""
    if error.token.type == EOF_TOKEN:
        return _position_error(EOF_MESSAGE, error)
    message = TOKEN_TEMPLATE.format(token=error.token)
    return _position_error(message, error)


def _position_error(message: str, error: object) -> ParseError:
    """Build a parse error from a Lark exception."""
    line = _position_value(error, "line")
    column = _position_value(error, "column")
    return ParseError(message, line, column)


def _position_value(error: object, name: str) -> int:
    """Read a non-negative integer attribute of an exception."""
    value = getattr(error, name, NO_POSITION)
    if isinstance(value, int) and value > NO_POSITION:
        return value
    return NO_POSITION
