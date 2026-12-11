"""CLI bọc ``calc`` và ``strings`` bằng ``argparse`` (spec 004-cli).

``main`` không bao giờ gọi ``sys.exit`` và không để traceback lọt ra ngoài:
mọi lỗi được in xuống ``stderr`` kèm mã thoát 2, stdout chỉ chứa kết quả.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable
from typing import Any, NoReturn

from calc import add, divide, mul, sub
from strings import slugify, summarize

EXIT_OK = 0
EXIT_USAGE = 2


class CliError(Exception):
    """Lỗi có chủ đích của CLI: in ``message`` (kèm ``usage`` nếu có) ra stderr."""

    def __init__(self, message: str, usage: str | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.usage = usage


class ParserExit(Exception):
    """Thay cho ``sys.exit`` của argparse (ví dụ khi chạy ``--help``)."""

    def __init__(self, code: int) -> None:
        super().__init__(f"exit({code})")
        self.code = code


class _Parser(argparse.ArgumentParser):
    """ArgumentParser không tự in, không tự thoát: mọi lỗi đi qua exception."""

    def error(self, message: str) -> NoReturn:
        raise CliError(message, self.format_usage())

    def exit(self, status: int = 0, message: str | None = None) -> NoReturn:
        raise ParserExit(status)


_OPS: dict[str, Callable[[Any, Any], Any]] = {
    "add": add,
    "sub": sub,
    "mul": mul,
    "div": divide,
}


def _number(raw: str, label: str) -> int | float:
    """Đổi xâu thành số nguyên, nếu không được thì số thực; sai → CliError."""
    try:
        return int(raw)
    except ValueError:
        pass
    try:
        return float(raw)
    except ValueError:
        raise CliError(f"{label} phải là số, nhận được {raw!r}") from None


def _run_calc(args: argparse.Namespace) -> str:
    """Chạy phép tính ``args.command``; ``div`` luôn in kết quả dạng float."""
    func = _OPS[args.command]
    a = _number(args.a, "A")
    b = _number(args.b, "B")
    try:
        result = func(a, b)
    except ValueError as exc:  # chặn chia cho 0
        raise CliError(str(exc)) from None
    if args.command == "div":
        return str(float(result))
    return str(result)


def _run_slugify(args: argparse.Namespace) -> str:
    return slugify(args.text)


def _run_summarize(args: argparse.Namespace) -> str:
    try:
        return summarize(args.text, args.max_words)
    except ValueError as exc:  # max_words <= 0
        raise CliError(str(exc)) from None


_HANDLERS: dict[str, Callable[[argparse.Namespace], str]] = {
    "add": _run_calc,
    "sub": _run_calc,
    "mul": _run_calc,
    "div": _run_calc,
    "slugify": _run_slugify,
    "summarize": _run_summarize,
}


def build_parser() -> argparse.ArgumentParser:
    """Tạo parser với các subcommand add/sub/mul/div/slugify/summarize."""
    parser = _Parser(prog="cli.py", description="CLI tính toán và xử lý chuỗi.")
    commands = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")

    for name, help_text in (
        ("add", "cộng hai số"),
        ("sub", "trừ hai số"),
        ("mul", "nhân hai số"),
        ("div", "chia hai số, in kết quả dạng float"),
    ):
        operand = commands.add_parser(name, help=help_text)
        operand.add_argument("a", help="số hạng thứ nhất")
        operand.add_argument("b", help="số hạng thứ hai")

    slug = commands.add_parser("slugify", help="chuyển TEXT thành slug")
    slug.add_argument("text", help="chuỗi cần chuyển thành slug")

    summary = commands.add_parser("summarize", help="rút gọn TEXT còn tối đa N từ")
    summary.add_argument("text", help="chuỗi cần rút gọn")
    summary.add_argument(
        "--max-words", type=int, required=True, help="số từ tối đa (phải > 0)"
    )

    return parser


def _fail(message: str, usage: str | None = None) -> int:
    """In usage (nếu có) và thông báo lỗi ra stderr, trả mã 2."""
    if usage:
        sys.stderr.write(usage)
    print(f"cli.py: error: {message}", file=sys.stderr)
    return EXIT_USAGE


def main(argv: list[str] | None = None) -> int:
    """Chạy CLI với ``argv`` và trả về mã thoát (0 được, 2 khi lỗi đầu vào)."""
    parser = build_parser()
    try:
        args = parser.parse_args(sys.argv[1:] if argv is None else list(argv))
        output = _HANDLERS[args.command](args)
    except CliError as exc:
        return _fail(exc.message, exc.usage)
    except ParserExit as exc:  # --help đã in xong, chỉ cần trả mã
        return exc.code
    except ValueError as exc:  # chốt an toàn, không để traceback lọt ra
        return _fail(str(exc))
    print(output)
    return EXIT_OK
