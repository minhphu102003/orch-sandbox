"""Hàm tính toán nhỏ dùng cho smoke test orchestrator."""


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
