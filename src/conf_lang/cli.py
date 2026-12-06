"""Command line interface of the configuration translator."""

import argparse
import sys
from typing import Optional, Sequence

from .errors import TranslationError
from .evaluator import Evaluator
from .parser import build_parser, parse_source
from .yaml_writer import to_yaml

EXIT_SUCCESS = 0
EXIT_FAILURE = 1
PROGRAM_NAME = "conflang"
INPUT_SHORT = "-i"
INPUT_LONG = "--input"
INPUT_METAVAR = "FILE"
INPUT_HELP = "путь к файлу с исходной конфигурацией"
PROGRAM_DESCRIPTION = (
    "Переводит конфигурацию учебного языка в YAML "
    "и печатает результат в стандартный вывод."
)
ERROR_PREFIX = "ошибка: "
READ_FAILURE = "не удалось прочитать файл {path}: {reason}"
DECODE_FAILURE = "файл {path} не является текстом в кодировке UTF-8"


def create_argument_parser() -> argparse.ArgumentParser:
    """Create the command line parser with all supported options."""
    parser = argparse.ArgumentParser(
        prog=PROGRAM_NAME,
        description=PROGRAM_DESCRIPTION,
    )
    parser.add_argument(
        INPUT_SHORT,
        INPUT_LONG,
        required=True,
        metavar=INPUT_METAVAR,
        help=INPUT_HELP,
    )
    return parser


def read_source(path: str) -> str:
    """Read the configuration file as UTF-8 text."""
    try:
        with open(path, "r", encoding="utf-8") as stream:
            return stream.read()
    except UnicodeDecodeError as error:
        raise TranslationError(DECODE_FAILURE.format(path=path)) from error
    except OSError as error:
        reason = error.strerror or str(error)
        raise TranslationError(
            READ_FAILURE.format(path=path, reason=reason)
        ) from error


def translate(text: str) -> str:
    """Translate configuration source text into YAML text."""
    tree = parse_source(text, build_parser())
    value = Evaluator().evaluate(tree)
    return to_yaml(value)


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Run the command line tool and return its exit code."""
    arguments = create_argument_parser().parse_args(argv)
    try:
        sys.stdout.write(translate(read_source(arguments.input)))
    except TranslationError as error:
        print(f"{ERROR_PREFIX}{error}", file=sys.stderr)
        return EXIT_FAILURE
    return EXIT_SUCCESS
