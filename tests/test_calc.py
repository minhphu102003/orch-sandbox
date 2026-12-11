import pytest

from calc import add, divide, mul, sub


def test_add() -> None:
    assert add(2, 3) == 5


def test_sub() -> None:
    assert sub(5, 3) == 2


def test_mul() -> None:
    assert mul(2, 3) == 6


def test_mul_by_zero() -> None:
    assert mul(0, 5) == 0


def test_divide_whole_quotient() -> None:
    assert divide(6, 3) == 2.0


def test_divide_fractional_quotient() -> None:
    assert divide(1, 2) == 0.5


def test_divide_seven_by_two() -> None:
    assert divide(7, 2) == 3.5


def test_divide_returns_float() -> None:
    assert isinstance(divide(6, 3), float)


def test_divide_negative_numbers() -> None:
    assert divide(-6, 3) == -2.0
    assert divide(6, -3) == -2.0
    assert divide(-7, -2) == 3.5


def test_divide_zero_numerator() -> None:
    assert divide(0, 5) == 0.0


def test_divide_by_zero_raises_value_error() -> None:
    with pytest.raises(ValueError, match="^division by zero$"):
        divide(6, 0)


def test_divide_negative_by_zero_raises_value_error() -> None:
    with pytest.raises(ValueError, match="^division by zero$"):
        divide(-6, 0)


def test_divide_zero_by_zero_raises_value_error() -> None:
    with pytest.raises(ValueError, match="^division by zero$"):
        divide(0, 0)
