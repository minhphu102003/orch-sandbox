"""Token bucket rate limiter with an injectable clock (stdlib only).

Thời gian lấy từ tham số ``clock`` (mặc định ``time.monotonic``) để test
hoàn toàn tất định, không cần sleep.
"""

import time
from typing import Callable


class TokenBucket:
    """Bucket đầy ``capacity`` token lúc khởi tạo, refill tuyến tính theo giờ.

    >>> bucket = TokenBucket(2, 1, clock=lambda: 0.0)
    >>> bucket.try_consume()
    True
    """

    def __init__(
        self,
        capacity: float,
        refill_per_second: float,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        if refill_per_second < 0:
            raise ValueError("refill_per_second must be non-negative")
        self._capacity = float(capacity)
        self._refill_per_second = float(refill_per_second)
        self._clock = clock
        self._tokens = self._capacity
        self._last_refill = clock()

    def _refill(self) -> None:
        """Cộng token theo thời gian trôi qua; không bao giờ vượt capacity.

        Clock lùi backwards (đồng hồ giả không nghiêm ngặt) bị bỏ qua:
        giữa nguyên token và mốc thời gian cũ.
        """
        now = self._clock()
        elapsed = now - self._last_refill
        if elapsed > 0:
            self._tokens = min(
                self._capacity, self._tokens + elapsed * self._refill_per_second
            )
            self._last_refill = now

    def tokens(self) -> float:
        """Số token hiện có, đã refill theo clock."""
        self._refill()
        return self._tokens

    def try_consume(self, amount: float = 1.0) -> bool:
        """Trừ ``amount`` token nếu đủ; ngược lại không đổi gì, trả False."""
        if amount <= 0:
            raise ValueError("amount must be positive")
        self._refill()
        if self._tokens >= amount:
            self._tokens -= amount
            return True
        return False

    def retry_after(self, amount: float = 1.0) -> float:
        """Số giây phải chờ để đủ ``amount`` token; 0.0 nếu đang đủ.

        Không bao giờ đủ nữa (refill = 0) thì trả ``inf``.
        """
        if amount <= 0:
            raise ValueError("amount must be positive")
        self._refill()
        missing = amount - self._tokens
        if missing <= 0:
            return 0.0
        if self._refill_per_second == 0:
            return float("inf")
        return missing / self._refill_per_second
