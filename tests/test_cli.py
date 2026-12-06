"""Tests for the command line interface."""

from conf_lang.cli import EXIT_FAILURE, EXIT_SUCCESS, main, translate

SIMPLE_SOURCE = "{ a : 1; }"
SIMPLE_YAML = "a: 1\n"


def test_translate_returns_yaml():
    """Translation returns YAML text."""
    assert translate(SIMPLE_SOURCE) == SIMPLE_YAML


def test_reads_file_and_writes_stdout(tmp_path, capsys):
    """The input file is read and the result goes to stdout."""
    path = tmp_path / "config.cfg"
    path.write_text(SIMPLE_SOURCE, encoding="utf-8")
    code = main(["--input", str(path)])
    assert code == EXIT_SUCCESS
    assert capsys.readouterr().out == SIMPLE_YAML


def test_supports_short_flag(tmp_path, capsys):
    """The short input flag works the same way."""
    path = tmp_path / "config.cfg"
    path.write_text(SIMPLE_SOURCE, encoding="utf-8")
    code = main(["-i", str(path)])
    assert code == EXIT_SUCCESS
    assert capsys.readouterr().out == SIMPLE_YAML


def test_reports_missing_file(tmp_path, capsys):
    """A missing file produces a message and a failure code."""
    missing = tmp_path / "absent.cfg"
    code = main(["--input", str(missing)])
    captured = capsys.readouterr()
    assert code == EXIT_FAILURE
    assert "ошибка" in captured.err
    assert captured.out == ""


def test_reports_syntax_error(tmp_path, capsys):
    """A syntax error is reported on stderr."""
    path = tmp_path / "broken.cfg"
    path.write_text("{ a : 1 }", encoding="utf-8")
    code = main(["--input", str(path)])
    captured = capsys.readouterr()
    assert code == EXIT_FAILURE
    assert "строка" in captured.err
    assert "ошибка" in captured.err
    assert captured.out == ""


def test_reports_semantic_error(tmp_path, capsys):
    """An unknown constant is reported on stderr."""
    path = tmp_path / "unknown.cfg"
    path.write_text("{ a : ?(MISS); }", encoding="utf-8")
    code = main(["--input", str(path)])
    captured = capsys.readouterr()
    assert code == EXIT_FAILURE
    assert "неизвестная константа" in captured.err
