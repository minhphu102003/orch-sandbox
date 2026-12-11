"""Tests tất định cho TokenBucket — dùng clock giả, không sleep."""

import math

import pytest

from ratelimit import TokenBucket


class FakeClock:
    """Đồng hồ nhảy tức thời theo advance()."""

    def __init__(self, now: float = 0.0) -> None:
        self.now = now

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


def make_bucket(
    capacity: float = 10.0, refill_per_second: float = 2.0, now: float = 0.0
) -> tuple[TokenBucket, FakeClock]:
    clock = FakeClock(now)
    return TokenBucket(capacity, refill_per_second, clock=clock), clock


# --- Khởi tạo và refill ---------------------------------------------------


def test_starts_full() -> None:
    bucket, _ = make_bucket(capacity=5.0)
    assert bucket.tokens() == 5.0


def test_refill_is_linear_in_elapsed_time() -> None:
    bucket, clock = make_bucket(capacity=10.0, refill_per_second=2.0)
    assert bucket.try_consume(10.0)
    clock.advance(1.5)
    assert bucket.tokens() == pytest.approx(3.0)
    clock.advance(0.5)
    assert bucket.tokens() == pytest.approx(4.0)


def test_refill_caps_at_capacity() -> None:
    bucket, clock = make_bucket(capacity=10.0, refill_per_second=2.0)
    assert bucket.try_consume(4.0)
    clock.advance(1000.0)
    assert bucket.tokens() == 10.0


def test_zero_refill_never_adds_tokens() -> None:
    bucket, clock = make_bucket(capacity=4.0, refill_per_second=0.0)
    assert bucket.try_consume(4.0)
    clock.advance(100.0)
    assert bucket.tokens() == 0.0


def test_default_clock_is_monotonic() -> None:
    bucket = TokenBucket(3.0, 1.0)
    assert bucket.tokens() == pytest.approx(3.0, abs=1e-6)


# --- try_consume -----------------------------------------------------------


def test_try_consume_success_deducts() -> None:
    bucket, _ = make_bucket(capacity=10.0)
    assert bucket.try_consume(3.0) is True
    assert bucket.tokens() == 7.0


def test_try_consume_default_amount_is_one() -> None:
    bucket, _ = make_bucket(capacity=2.0, refill_per_second=0.0)
    assert bucket.try_consume() is True
    assert bucket.try_consume() is True
    assert bucket.try_consume() is False


def test_try_consume_insufficient_leaves_state_unchanged() -> None:
    bucket, _ = make_bucket(capacity=10.0, refill_per_second=0.0)
    assert bucket.try_consume(9.0) is True
    assert bucket.try_consume(2.0) is False
    assert bucket.tokens() == 1.0


def test_blocked_when_empty_until_refill() -> None:
    bucket, clock = make_bucket(capacity=1.0, refill_per_second=1.0)
    assert bucket.try_consume(1.0) is True
    assert bucket.try_consume(1.0) is False
    clock.advance(0.25)
    assert bucket.try_consume(1.0) is False
    clock.advance(0.75)
    assert bucket.try_consume(1.0) is True
    assert bucket.tokens() == pytest.approx(0.0)


def test_amount_beyond_capacity_never_allowed() -> None:
    bucket, clock = make_bucket(capacity=5.0, refill_per_second=10.0)
    assert bucket.try_consume(6.0) is False
    clock.advance(100.0)
    assert bucket.try_consume(6.0) is False


# --- retry_after -------------------------------------------------------------


def test_retry_after_zero_when_enough_tokens() -> None:
    bucket, _ = make_bucket(capacity=10.0)
    assert bucket.retry_after(10.0) == 0.0
    assert bucket.retry_after() == 0.0


def test_retry_after_reports_wait_seconds() -> None:
    bucket, clock = make_bucket(capacity=10.0, refill_per_second=2.0)
    assert bucket.try_consume(10.0)
    assert bucket.retry_after(5.0) == pytest.approx(2.5)
    # Chờ đúng số giây đó rồi tiêu thì thành công.
    clock.advance(2.5)
    assert bucket.try_consume(5.0) is True


def test_retry_after_never_refills_with_infinite_wait() -> None:
    bucket, _ = make_bucket(capacity=4.0, refill_per_second=0.0)
    assert bucket.try_consume(4.0)
    assert bucket.retry_after(1.0) == math.inf


def test_retry_after_does_not_consume() -> None:
    bucket, _ = make_bucket(capacity=2.0, refill_per_second=0.0)
    assert bucket.retry_after(2.0) == 0.0
    assert bucket.retry_after(3.0) == math.inf
    assert bucket.tokens() == 2.0


# --- Biên capacity ------------------------------------------------------------


def test_boundary_consume_exactly_capacity() -> None:
    bucket, _ = make_bucket(capacity=7.0, refill_per_second=0.0)
    assert bucket.try_consume(7.0) is True
    assert bucket.tokens() == 0.0
    assert bucket.try_consume(0.0000001) is False


def test_fractional_capacity_and_tokens() -> None:
    bucket, clock = make_bucket(capacity=0.5, refill_per_second=0.1)
    assert bucket.try_consume(0.5) is True
    clock.advance(3.0)
    assert bucket.tokens() == pytest.approx(0.3)


# --- ValueError ----------------------------------------------------------------


@pytest.mark.parametrize("capacity", [0.0, -1.0])
def test_invalid_capacity_raises(capacity: float) -> None:
    with pytest.raises(ValueError, match="capacity must be positive"):
        TokenBucket(capacity, 1.0, clock=FakeClock())


@pytest.mark.parametrize("refill", [-0.5, -1.0])
def test_negative_refill_rate_raises(refill: float) -> None:
    with pytest.raises(ValueError, match="refill_per_second must be non-negative"):
        TokenBucket(5.0, refill, clock=FakeClock())


@pytest.mark.parametrize("amount", [0.0, -2.0])
def test_invalid_amount_try_consume_raises(amount: float) -> None:
    bucket, _ = make_bucket()
    with pytest.raises(ValueError, match="amount must be positive"):
        bucket.try_consume(amount)


@pytest.mark.parametrize("amount", [0.0, -2.0])
def test_invalid_amount_retry_after_raises(amount: float) -> None:
    bucket, _ = make_bucket()
    with pytest.raises(ValueError, match="amount must be positive"):
        bucket.retry_after(amount)


def test_zero_refill_rate_is_allowed() -> None:
    bucket = TokenBucket(1.0, 0.0, clock=FakeClock())
    assert bucket.tokens() == 1.0
