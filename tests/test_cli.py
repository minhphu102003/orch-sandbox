"""Test CLI (spec 004-cli): gọi trực tiếp ``main`` với capsys, không spawn process."""

import pytest

from cli import main


def _run(
    capsys: pytest.CaptureFixture[str], argv: list[str]
) -> tuple[int, str, str]:
    """Gọi ``main(argv)``, trả về ``(code, stdout, stderr)``."""
    code = main(argv)
    captured = capsys.readouterr()
    return code, captured.out, captured.err


# ---------------------------------------------------------------- các subcommand


def test_add_prints_integer_result(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = _run(capsys, ["add", "2", "3"])
    assert (code, out, err) == (0, "5\n", "")


def test_sub_prints_result(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = _run(capsys, ["sub", "2", "5"])
    assert (code, out, err) == (0, "-3\n", "")


def test_mul_prints_result(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = _run(capsys, ["mul", "-4", "6"])
    assert (code, out, err) == (0, "-24\n", "")


def test_div_prints_float_for_exact_division(
    capsys: pytest.CaptureFixture[str],
) -> None:
    code, out, err = _run(capsys, ["div", "6", "3"])
    assert (code, out, err) == (0, "2.0\n", "")


def test_div_prints_float_for_remainder(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = _run(capsys, ["div", "7", "2"])
    assert (code, out, err) == (0, "3.5\n", "")


def test_slugify_prints_slug(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = _run(capsys, ["slugify", "ĐÂY là Ví Dụ!"])
    assert (code, out, err) == (0, "day-la-vi-du\n", "")


def test_slugify_empty_text_prints_blank_line(
    capsys: pytest.CaptureFixture[str],
) -> None:
    code, out, err = _run(capsys, ["slugify", "!@#"])
    assert (code, out, err) == (0, "\n", "")


def test_summarize_truncates_to_max_words(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = _run(capsys, ["summarize", "a b c d e", "--max-words", "3"])
    assert (code, out, err) == (0, "a b c\n", "")


def test_summarize_keeps_short_text(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = _run(capsys, ["summarize", "một hai", "--max-words", "10"])
    assert (code, out, err) == (0, "một hai\n", "")


def test_summarize_accepts_equals_syntax(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = _run(capsys, ["summarize", "x y z", "--max-words=2"])
    assert (code, out, err) == (0, "x y\n", "")


def test_float_operands_are_accepted(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = _run(capsys, ["add", "1.5", "2"])
    assert (code, out, err) == (0, "3.5\n", "")


# ----------------------------------------------------------------- đầu vào sai


def test_add_non_numeric_first_operand(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = _run(capsys, ["add", "x", "2"])
    assert code == 2
    assert out == ""
    assert "A phải là số" in err
    assert "Traceback" not in err


def test_mul_non_numeric_second_operand(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = _run(capsys, ["mul", "3", "abc"])
    assert code == 2
    assert out == ""
    assert "B phải là số" in err
    assert "Traceback" not in err


def test_div_by_zero_reports_message(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = _run(capsys, ["div", "6", "0"])
    assert code == 2
    assert out == ""
    assert "division by zero" in err
    assert "Traceback" not in err


def test_div_by_zero_with_float_zero(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = _run(capsys, ["div", "6", "0.0"])
    assert code == 2
    assert out == ""
    assert "division by zero" in err


def test_no_arguments_prints_usage(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = _run(capsys, [])
    assert code == 2
    assert out == ""
    assert "usage:" in err
    assert "COMMAND" in err


def test_unknown_subcommand(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = _run(capsys, ["pow", "2", "3"])
    assert code == 2
    assert out == ""
    assert "usage:" in err
    assert "invalid choice" in err


def test_missing_operand_still_prints_usage(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = _run(capsys, ["add", "1"])
    assert code == 2
    assert out == ""
    assert "usage:" in err


def test_summarize_requires_max_words(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = _run(capsys, ["summarize", "a b c"])
    assert code == 2
    assert out == ""
    assert "usage:" in err
    assert "--max-words" in err


def test_summarize_non_numeric_max_words(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = _run(capsys, ["summarize", "a b c", "--max-words", "abc"])
    assert code == 2
    assert out == ""
    assert "usage:" in err
    assert "Traceback" not in err


def test_summarize_zero_max_words(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = _run(capsys, ["summarize", "a b c", "--max-words", "0"])
    assert code == 2
    assert out == ""
    assert "max_words must be positive" in err
    assert "Traceback" not in err


def test_summarize_negative_max_words(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = _run(capsys, ["summarize", "a b c", "--max-words", "-2"])
    assert code == 2
    assert out == ""
    assert "max_words must be positive" in err


# ------------------------------------------------------------- ràng buộc khác


def test_main_returns_int_without_system_exit(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert isinstance(main(["add", "1", "1"]), int)
    capsys.readouterr()


def test_help_exits_zero(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = _run(capsys, ["--help"])
    assert code == 0
    assert "usage:" in out
    assert err == ""
