"""Hàm tính toán nhỏ dùng cho smoke test orchestrator."""

import math


def add(a: int, b: int) -> int:
    return a + b


def sub(a: int, b: int) -> int:
    return a - b


def mul(a: int, b: int) -> int:
    return a * b


def divide(a: int, b: int) -> float:
    """Chia hai số, trả về thương dạng float; chặn chia cho 0."""
    if b == 0:
        raise ValueError("division by zero")
    return a / b


def sqrt(a: float) -> float:
    """Căn bậc hai của a; chặn đầu vào âm."""
    if a < 0:
        raise ValueError("negative input")
    return math.sqrt(a)
