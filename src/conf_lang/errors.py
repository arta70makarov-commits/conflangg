"""Errors raised while a configuration file is translated."""

NO_POSITION = 0


class TranslationError(Exception):
    """Base class for problems found in a configuration file."""

    def __init__(
        self,
        message: str,
        line: int = NO_POSITION,
        column: int = NO_POSITION,
    ) -> None:
        """Store the message together with an optional position."""
        super().__init__(message)
        self.message = message
        self.line = line
        self.column = column

    def __str__(self) -> str:
        """Prefix the message with the position when it is known."""
        if self.line == NO_POSITION:
            return self.message
        return f"строка {self.line}, столбец {self.column}: {self.message}"


class ParseError(TranslationError):
    """Syntax error found while the source text is parsed."""


class EvaluationError(TranslationError):
    """Semantic error found while constants are resolved."""
