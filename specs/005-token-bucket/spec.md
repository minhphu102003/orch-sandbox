---
title: Token bucket có đồng hồ tiêm được
touches:
  - ratelimit.py
  - tests/test_ratelimit.py
---

## Mục tiêu

Tạo `ratelimit.py` với `TokenBucket`, thời gian lấy từ tham số `clock`
(mặc định `time.monotonic`) để test tất định.

## Yêu cầu

```python
class TokenBucket:
    def __init__(self, capacity: float, refill_per_second: float, clock: Callable[[], float] = time.monotonic) -> None: ...
    def tokens(self) -> float: ...          # số token hiện có, đã refill
    def try_consume(self, amount: float = 1.0) -> bool: ...
    def retry_after(self, amount: float = 1.0) -> float: ...  # 0.0 nếu đủ token
```

- Khởi tạo đầy `capacity` token; token không vượt `capacity`.
- Refill tuyến tính theo thời gian trôi qua kể từ lần cập nhật trước.
- `try_consume` trừ token khi đủ, ngược lại không đổi gì và trả `False`.
- `capacity <= 0`, `refill_per_second < 0`, `amount <= 0` → `ValueError`.
- Không dùng `sleep` trong test; dùng clock giả.

## Tiêu chí chấp nhận

- Test: refill theo thời gian, tiêu hao đúng, chặn khi cạn, `retry_after`,
  biên `capacity`, và các trường hợp `ValueError`.
